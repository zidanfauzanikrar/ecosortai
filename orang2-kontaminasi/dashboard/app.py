#!/usr/bin/env python3
"""EcoSort AI — Waste Audit Dashboard (Orang 2: kontaminasi + dashboard).

STATUS KOMPONEN (JUJUR, TIDAK DIPALSUKAN):
- Model kontaminasi (bersih / terkontaminasi):
  NYATA bila file bobot ../best_kontaminasi_full.pt tersedia
  (MobileNetV3-Large full fine-tuning, test acc 0,7333, macro-F1 0,6520).
  Bila file bobot tidak ada atau gagal dimuat, /api/health melapor nyata=false
  dan /api/predict mengembalikan HTTP 503 (tanpa tebakan palsu).
- Model jenis plastik (PET / HDPE / PP / non-plastik):
  Titik integrasi load_jenis_model() dan predict_jenis() sudah disiapkan
  (env ECOSORT_JENIS_MODEL, muat aman weights_only=True). Selama bobot Zidan
  (best_jenis.pt) belum tersedia, jalur ini tetap STUB / INPUT MANUAL dengan
  jenis_nyata: false — TIDAK ada model jenis pengganti atau tebakan acak.

Stack: stdlib http.server + PyTorch CPU + Pillow (tanpa Flask).
Jalan: python app.py [--host 127.0.0.1] [--port 8765]
Uji : python app.py --selftest
"""
import argparse
import csv
import html as html_lib
import io
import json
import os
import sys
import tempfile
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("ECOSORT_MODEL", BASE.parent / "best_kontaminasi_full.pt"))
JENIS_MODEL_PATH = Path(os.environ.get("ECOSORT_JENIS_MODEL", BASE.parent / "best_jenis.pt"))
AUDIT_CSV = Path(os.environ.get("ECOSORT_AUDIT_CSV", BASE / "data" / "audit.csv"))

DEFAULT_THRESHOLD = 0.70  # val full fine-tuning: manual 16,2%, akurasi lolos 0,7960
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
INPUT_SIZE = (224, 224)

# Urutan kelas sesuai role1_training.ipynb (ImageFolder alfabetis)
JENIS_CLASSES_DEFAULT = ["HDPE", "PET", "PP", "non_plastik"]
JENIS_UI_OPTIONS = ["PET", "HDPE", "PP", "non-plastik"]

CSV_FIELDS = [
    "waktu", "nama_file", "jenis_plastik", "jenis_sumber", "jenis_keyakinan",
    "kontaminasi", "skor_bersih", "skor_terkontaminasi", "keyakinan",
    "ambang", "rekomendasi", "alasan",
]
_lock = threading.Lock()


def normalize_jenis(val):
    """Samakan variasi label 'non_plastik' vs 'non-plastik' ke bentuk tampilan UI."""
    v = (val or "").strip()
    if v in ("non_plastik", "non-plastik"):
        return "non-plastik"
    return v


# ---------- logika rekomendasi (murni, bisa di-selftest) ----------
def recommend(jenis, kontaminasi, keyakinan, ambang=DEFAULT_THRESHOLD, jenis_keyakinan=None):
    """Gabungan jenis + kontaminasi -> rekomendasi tindakan jalur PET.

    Aturan audit jalur PET:
    1. Bila skor keyakinan kontaminasi (atau jenis jika model jenis nyata aktif)
       di bawah ambang -> PERIKSA_MANUAL.
    2. non-plastik -> RESIDU.
    3. plastik terkontaminasi -> CUCI_DULU.
    4. PET bersih -> PET_BERSIH.
    5. HDPE / PP bersih -> RESIDU (keluar dari jalur PET, pisahkan manual).
    """
    jenis_norm = normalize_jenis(jenis)
    if keyakinan < ambang:
        return "PERIKSA_MANUAL", f"Keyakinan kontaminasi {keyakinan:.2f} di bawah ambang {ambang:.2f}."
    if jenis_keyakinan is not None and jenis_keyakinan < ambang:
        return "PERIKSA_MANUAL", f"Keyakinan model jenis {jenis_keyakinan:.2f} di bawah ambang {ambang:.2f}."
    if jenis_norm == "non-plastik":
        return "RESIDU", "Bukan plastik, tidak masuk jalur daur ulang plastik."
    if kontaminasi == "terkontaminasi":
        return "CUCI_DULU", f"{jenis_norm} terkontaminasi visual: cuci dulu sebelum masuk jalur daur ulang."
    if jenis_norm == "PET":
        return "PET_BERSIH", "PET bersih visual, siap masuk jalur daur ulang PET."
    return "RESIDU", f"{jenis_norm} bersih tetapi bukan PET: pisahkan dari jalur PET (residu jalur ini)."


# ---------- model kontaminasi nyata (Orang 2) ----------
_model, _classes, _model_err = None, ["bersih", "terkontaminasi"], None


def load_model():
    global _model, _classes, _model_err
    if not MODEL_PATH.exists():
        _model = None
        _model_err = f"File bobot tidak ditemukan: {MODEL_PATH}"
        print(f"[kontaminasi] BELUM TERMUAT ({_model_err})", file=sys.stderr, flush=True)
        return
    try:
        import torch
        from torchvision import models
        ck = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
        _classes = list(ck["classes"])
        m = models.mobilenet_v3_large(weights=None)
        m.classifier[3] = torch.nn.Linear(m.classifier[3].in_features, len(_classes))
        m.load_state_dict(ck["state_dict"])
        m.eval()
        _model = m
        _model_err = None
        print(
            f"[kontaminasi] MODEL NYATA dimuat: {MODEL_PATH} kelas={_classes} "
            f"epoch={ck.get('best_epoch')} val_macroF1={ck.get('val_macro_f1', 0):.4f}",
            flush=True,
        )
    except Exception as e:
        _model = None
        _model_err = f"{type(e).__name__}: {e}"
        print(f"[kontaminasi] GAGAL dimuat ({_model_err})", file=sys.stderr, flush=True)


def _preprocess(img_bytes):
    from PIL import Image, ImageOps
    from torchvision import transforms
    img = ImageOps.exif_transpose(Image.open(io.BytesIO(img_bytes))).convert("RGB")
    tf = transforms.Compose([
        transforms.Resize(INPUT_SIZE),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    return tf(img).unsqueeze(0)


def predict_contamination(img_bytes):
    """Kontrak keluaran: (label, skor_dict, keyakinan_maks)
    Sesuai skema tim: {"kontaminasi": {"status": "BERSIH|TERKONTAMINASI", "skor_keyakinan": 0.0}}
    """
    import torch
    x = _preprocess(img_bytes)
    with torch.no_grad():
        probs = torch.softmax(_model(x), dim=1)[0].tolist()
    skor = {c: round(float(p), 4) for c, p in zip(_classes, probs)}
    label = max(skor, key=skor.get)
    return label, skor, skor[label]


# ---------- titik integrasi model jenis plastik (Orang 1 / Zidan) ----------
_jenis_model = None
_jenis_classes = list(JENIS_CLASSES_DEFAULT)
_jenis_err = "Bobot model jenis Zidan (best_jenis.pt) belum tersedia."


def load_jenis_model():
    """Memuat bobot model jenis Zidan bila tersedia, aman dengan weights_only=True.

    Kontrak file yang diterima (env ECOSORT_JENIS_MODEL, default ../best_jenis.pt):
    1. state_dict murni MobileNetV3-Large 4 kelas ['HDPE', 'PET', 'PP', 'non_plastik'], ATAU
    2. dict {"state_dict": ..., "classes": [...]} (opsional).
    Bila file belum ada atau gagal dimuat, dashboard jujur kembali ke mode STUB/manual.
    """
    global _jenis_model, _jenis_classes, _jenis_err
    if not JENIS_MODEL_PATH.exists():
        _jenis_model = None
        _jenis_err = f"File bobot belum tersedia: {JENIS_MODEL_PATH.name} (mode STUB/manual aktif)"
        print(f"[jenis] STUB/MANUAL ({_jenis_err})", flush=True)
        return
    try:
        import torch
        from torchvision import models
        raw = torch.load(JENIS_MODEL_PATH, map_location="cpu", weights_only=True)
        if isinstance(raw, dict) and "state_dict" in raw:
            state = raw["state_dict"]
            classes = list(raw.get("classes", JENIS_CLASSES_DEFAULT))
        else:
            state = raw
            env_cls = os.environ.get("ECOSORT_JENIS_CLASSES", "")
            classes = [c.strip() for c in env_cls.split(",") if c.strip()] or list(JENIS_CLASSES_DEFAULT)
        m = models.mobilenet_v3_large(weights=None)
        m.classifier[3] = torch.nn.Linear(m.classifier[3].in_features, len(classes))
        m.load_state_dict(state)
        m.eval()
        _jenis_model = m
        _jenis_classes = classes
        _jenis_err = None
        print(f"[jenis] MODEL NYATA dimuat: {JENIS_MODEL_PATH} kelas={_jenis_classes}", flush=True)
    except Exception as e:
        _jenis_model = None
        _jenis_err = f"{type(e).__name__}: {e}"
        print(f"[jenis] GAGAL dimuat, kembali ke STUB/manual ({_jenis_err})", file=sys.stderr, flush=True)


def predict_jenis(img_bytes, jenis_stub="PET"):
    """Titik integrasi prediksi jenis plastik dengan kontrak keluaran jelas.

    Masukan:
        img_bytes (bytes): byte gambar RGB.
        jenis_stub (str): nilai fallback manual saat model jenis belum terpasang.
    Keluaran (dict):
        {
            "jenis": "PET|HDPE|PP|non-plastik",
            "nyata": True | False,
            "sumber": "model_jenis_nyata" | "STUB/manual — bukan prediksi model Zidan",
            "skor_keyakinan": float | None,
            "skor_semua": dict | None,
        }
    """
    if _jenis_model is None:
        return {
            "jenis": normalize_jenis(jenis_stub),
            "nyata": False,
            "sumber": "STUB/manual — bukan prediksi model Zidan",
            "skor_keyakinan": None,
            "skor_semua": None,
        }
    import torch
    x = _preprocess(img_bytes)
    with torch.no_grad():
        probs = torch.softmax(_jenis_model(x), dim=1)[0].tolist()
    skor = {normalize_jenis(c): round(float(p), 4) for c, p in zip(_jenis_classes, probs)}
    top = max(skor, key=skor.get)
    return {
        "jenis": top,
        "nyata": True,
        "sumber": "model_jenis_nyata (MobileNetV3-Large)",
        "skor_keyakinan": skor[top],
        "skor_semua": skor,
    }


# ---------- audit CSV ----------
def audit_append(row):
    with _lock:
        AUDIT_CSV.parent.mkdir(parents=True, exist_ok=True)
        new = not AUDIT_CSV.exists()
        with AUDIT_CSV.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            if new:
                w.writeheader()
            w.writerow({k: row.get(k, "") for k in CSV_FIELDS})


def audit_read():
    if not AUDIT_CSV.exists():
        return []
    with AUDIT_CSV.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------- multipart minimal (field teks + satu file) ----------
def parse_multipart(body, content_type):
    if "boundary=" not in (content_type or ""):
        return {}, (None, b"")
    boundary = content_type.split("boundary=")[-1].split(";")[0].strip().strip('"').encode()
    fields, file = {}, (None, b"")
    for part in body.split(b"--" + boundary):
        if b"\r\n\r\n" not in part:
            continue
        head, data = part.split(b"\r\n\r\n", 1)
        data = data[:-2] if data.endswith(b"\r\n") else data
        head = head.decode("utf-8", "replace")
        name = head.split('name="')[1].split('"')[0] if 'name="' in head else ""
        if 'filename="' in head:
            file = (head.split('filename="')[1].split('"')[0], data)
        elif name:
            fields[name] = data.decode("utf-8", "replace")
    return fields, file


# ---------- UI satu halaman: datar, tanpa emoji, tanpa gradien, tanpa glassmorphism ----------
HTML = r"""<!doctype html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EcoSort AI — Waste Audit Dashboard</title>
<style>
  :root {
    --hijau: #146c3a;
    --hijau-muda: #e3f1e7;
    --gelap: #13221a;
    --teks: #1e2a24;
    --redup: #54645b;
    --latar: #f2f4f0;
    --kartu: #ffffff;
    --garis: #cfd7ce;
    --kuning: #8f5807;
    --kuning-muda: #f9eed9;
    --merah: #a5221a;
    --merah-muda: #f9e3e1;
    --abu-muda: #e8ece6;
    --biru: #1c4e80;
    --biru-muda: #e1ecf6;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif;
    background: var(--latar);
    color: var(--teks);
    font-size: 14px;
    line-height: 1.45;
  }
  header {
    background: var(--gelap);
    color: #ffffff;
    padding: 16px 24px;
    border-bottom: 3px solid var(--hijau);
  }
  .header-inner {
    max-width: 1180px;
    margin: 0 auto;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }
  header h1 { margin: 0; font-size: 20px; font-weight: 700; letter-spacing: -0.2px; }
  header p { margin: 3px 0 0; font-size: 12.5px; color: #cad6ce; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; }
  .chip {
    display: inline-block;
    font-size: 11px;
    font-weight: 700;
    padding: 4px 10px;
    border-radius: 4px;
    border: 1px solid transparent;
    letter-spacing: 0.2px;
  }
  .chip-nyata { background: var(--hijau-muda); color: var(--hijau); border-color: #a9ceb4; }
  .chip-stub { background: var(--kuning-muda); color: var(--kuning); border-color: #dfc18a; }
  .chip-gagal { background: var(--merah-muda); color: var(--merah); border-color: #deaba6; }
  .chip-info { background: #263a2f; color: #e4ece6; border-color: #3d5749; }

  main {
    max-width: 1180px;
    margin: 0 auto;
    padding: 18px 20px 30px;
    display: grid;
    grid-template-columns: 390px 1fr;
    gap: 16px;
    align-items: start;
  }
  @media (max-width: 900px) { main { grid-template-columns: 1fr; } }

  .card {
    background: var(--kartu);
    border: 1px solid var(--garis);
    border-radius: 8px;
    padding: 16px;
    margin-bottom: 16px;
  }
  .card:last-child { margin-bottom: 0; }
  h2 {
    margin: 0 0 10px;
    font-size: 15px;
    font-weight: 700;
    color: var(--gelap);
    border-bottom: 1px solid var(--abu-muda);
    padding-bottom: 6px;
  }
  .badge {
    display: inline-block;
    font-size: 10.5px;
    font-weight: 700;
    padding: 2px 7px;
    border-radius: 3px;
    vertical-align: 1px;
    margin-left: 4px;
  }
  .badge.nyata { background: var(--hijau-muda); color: var(--hijau); }
  .badge.stub { background: var(--kuning-muda); color: var(--kuning); }
  .badge.gagal { background: var(--merah-muda); color: var(--merah); }

  .dropzone {
    border: 2px dashed #9fb0a1;
    background: #f8faf7;
    border-radius: 6px;
    padding: 18px 12px;
    text-align: center;
    cursor: pointer;
    transition: border-color 0.15s, background-color 0.15s;
  }
  .dropzone.drag { border-color: var(--hijau); background: var(--hijau-muda); }
  .dropzone strong { display: block; font-size: 13.5px; color: var(--gelap); margin-bottom: 3px; }
  .dropzone span { font-size: 12px; color: var(--redup); }
  #foto { display: none; }
  #preview {
    width: 100%;
    max-height: 220px;
    object-fit: contain;
    margin-top: 10px;
    border: 1px solid var(--garis);
    border-radius: 6px;
    background: #ebeee9;
    display: none;
  }
  .photo-guide {
    background: #f7f9f6;
    border: 1px solid var(--abu-muda);
    border-radius: 6px;
    padding: 9px 11px;
    margin-top: 10px;
    font-size: 12px;
    color: var(--redup);
  }
  .photo-guide b { color: var(--teks); }
  .photo-guide ul { margin: 4px 0 0; padding-left: 16px; }
  .photo-guide li { margin-bottom: 2px; }

  label { display: block; font-size: 13px; font-weight: 600; margin: 13px 0 5px; }
  select, input[type="range"] { width: 100%; }
  select {
    padding: 8px 10px;
    border: 1px solid var(--garis);
    border-radius: 6px;
    background: #ffffff;
    font-size: 13.5px;
  }
  button.primary {
    width: 100%;
    margin-top: 14px;
    padding: 11px 16px;
    border: 0;
    border-radius: 6px;
    background: var(--hijau);
    color: #ffffff;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
  }
  button.primary:disabled { opacity: 0.55; cursor: not-allowed; }
  .note { font-size: 12px; color: var(--redup); margin: 6px 0 0; line-height: 1.45; }

  /* Kartu arti empat keputusan */
  .legend-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
    margin-top: 8px;
  }
  @media (max-width: 560px) { .legend-grid { grid-template-columns: 1fr; } }
  .leg {
    border: 1px solid var(--garis);
    border-left: 4px solid var(--redup);
    border-radius: 4px;
    padding: 7px 9px;
    font-size: 11.8px;
    background: #fbfcfa;
  }
  .leg b { display: block; font-size: 12px; margin-bottom: 2px; color: var(--gelap); }
  .leg.l-pet { border-left-color: var(--hijau); }
  .leg.l-cuci { border-left-color: var(--kuning); }
  .leg.l-residu { border-left-color: var(--merah); }
  .leg.l-manual { border-left-color: var(--biru); }

  /* Banner hasil gabungan berwarna datar */
  .rekom-box {
    border-radius: 6px;
    padding: 14px 16px;
    border: 1px solid var(--garis);
    background: var(--abu-muda);
    margin-bottom: 12px;
  }
  .rekom-box.st-PET_BERSIH { background: var(--hijau-muda); border-color: #9dc8ab; color: var(--hijau); }
  .rekom-box.st-CUCI_DULU { background: var(--kuning-muda); border-color: #dfc18a; color: var(--kuning); }
  .rekom-box.st-RESIDU { background: var(--merah-muda); border-color: #deaba6; color: var(--merah); }
  .rekom-box.st-PERIKSA_MANUAL { background: var(--biru-muda); border-color: #9ebcde; color: var(--biru); }
  .rekom-label { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; opacity: 0.85; }
  #rekom { font-size: 28px; font-weight: 800; margin: 2px 0 3px; letter-spacing: 0.3px; }
  #alasan { margin: 0; font-size: 13px; color: var(--teks); }

  .kv-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13px;
    padding: 6px 0;
    border-bottom: 1px solid var(--abu-muda);
  }
  .bar-wrap { margin: 9px 0 4px; }
  .bar-head { display: flex; justify-content: space-between; font-size: 12.5px; margin-bottom: 3px; font-weight: 600; }
  .bar { height: 14px; background: var(--abu-muda); border-radius: 4px; overflow: hidden; }
  .bar i { display: block; height: 100%; background: var(--hijau); width: 0%; }
  .bar.kotor i { background: var(--merah); }

  /* Ringkasan audit */
  .stats-grid {
    display: grid;
    grid-template-columns: repeat(6, 1fr);
    gap: 8px;
    margin-bottom: 12px;
  }
  @media (max-width: 780px) { .stats-grid { grid-template-columns: repeat(3, 1fr); } }
  .stat {
    border: 1px solid var(--garis);
    border-radius: 6px;
    padding: 8px 9px;
    background: #fafbf9;
  }
  .stat b { display: block; font-size: 18px; color: var(--gelap); line-height: 1.2; }
  .stat span { display: block; font-size: 10.5px; color: var(--redup); font-weight: 600; margin-top: 2px; }
  .stat small { display: block; font-size: 11px; color: var(--teks); }

  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { text-align: left; padding: 6px 7px; border-bottom: 1px solid var(--abu-muda); vertical-align: top; }
  th { background: #eaf0e8; color: var(--gelap); font-weight: 700; }
  .actions { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-top: 12px; }
  a.btn {
    display: inline-block;
    background: var(--gelap);
    color: #ffffff;
    text-decoration: none;
    padding: 8px 14px;
    border-radius: 6px;
    font-weight: 700;
    font-size: 12.5px;
  }
  .limit-list { margin: 4px 0 0; padding-left: 17px; font-size: 12.3px; color: var(--teks); }
  .limit-list li { margin-bottom: 4px; }
  .money-note {
    margin-top: 10px;
    padding: 8px 10px;
    background: #f7f9f6;
    border: 1px solid var(--garis);
    border-left: 3px solid var(--redup);
    font-size: 12px;
    color: var(--redup);
  }
  .kosong { font-size: 12.5px; color: var(--redup); margin: 8px 0 0; }
</style>
</head>
<body>
<header>
  <div class="header-inner">
    <div>
      <h1>EcoSort AI — Waste Audit Dashboard</h1>
      <p>Stasiun pemilahan berbantuan kamera (assisted sorting) · Sustainable Industry Hack 2026 · Orang 2</p>
    </div>
    <div class="chips">
      <span class="chip chip-info" id="chipKontam">Kontaminasi: memuat...</span>
      <span class="chip chip-info" id="chipJenis">Jenis: memuat...</span>
      <span class="chip chip-info" id="chipAmbang">Ambang: 0,70</span>
    </div>
  </div>
</header>

<main>
  <!-- Kolom kiri: Upload + Panduan + Arti 4 keputusan -->
  <section>
    <div class="card">
      <h2>1. Unggah foto kemasan</h2>
      <div class="dropzone" id="dropzone" tabindex="0" role="button" aria-label="Pilih atau letakkan foto kemasan">
        <strong>Seret dan letakkan foto di sini</strong>
        <span>atau klik untuk memilih file gambar (JPG / PNG)</span>
        <input type="file" id="foto" accept="image/*">
      </div>
      <img id="preview" alt="Pratinjau foto kemasan">

      <div class="photo-guide">
        <b>Panduan foto agar konsisten:</b>
        <ul>
          <li>Satu kemasan per foto di atas latar polos yang sama.</li>
          <li>Jarak 30–60 cm, kemasan mengisi 50–85% bingkai.</li>
          <li>Hindari bayangan tangan menutupi sisa makanan/cairan.</li>
        </ul>
      </div>

      <div id="jenisWrap">
        <label for="jenis">Jenis plastik <span class="badge stub" id="badgeJenisInput">STUB / INPUT MANUAL</span></label>
        <select id="jenis">
          <option value="PET">PET</option>
          <option value="HDPE">HDPE</option>
          <option value="PP">PP</option>
          <option value="non-plastik">non-plastik</option>
        </select>
        <p class="note" id="jenisNote">Model jenis plastik (Orang 1, Zidan, test acc 0,839) bobotnya belum terpasang. Pilihan di atas <b>bukan prediksi model</b>; ini input manual/stub sampai <code>best_jenis.pt</code> tersedia.</p>
      </div>

      <label for="ambang">Ambang keyakinan kontaminasi: <span id="ambangVal">0,70</span></label>
      <input type="range" id="ambang" min="0.50" max="0.95" step="0.05" value="0.70">
      <p class="note">Keyakinan di bawah ambang diarahkan ke <b>PERIKSA_MANUAL</b>. Default 0,70 dari sapuan validasi full fine-tuning (16,2% manual, akurasi lolos 0,796).</p>

      <button class="primary" id="kirim">Analisis foto</button>
      <p class="note" id="status"></p>
    </div>

    <div class="card">
      <h2>Arti empat keputusan sortir (jalur PET)</h2>
      <div class="legend-grid">
        <div class="leg l-pet"><b>PET_BERSIH</b>PET tanpa kotoran visual, masuk wadah daur ulang PET.</div>
        <div class="leg l-cuci"><b>CUCI_DULU</b>Plastik terkontaminasi visual, bersihkan sebelum didaur ulang.</div>
        <div class="leg l-residu"><b>RESIDU</b>Non-plastik, atau HDPE/PP bersih (keluar jalur PET; pisahkan manual).</div>
        <div class="leg l-manual"><b>PERIKSA_MANUAL</b>Keyakinan di bawah ambang; petugas wajib cek langsung.</div>
      </div>
    </div>
  </section>

  <!-- Kolom kanan: Hasil + Ringkasan Audit + Keterbatasan -->
  <section>
    <div class="card">
      <h2>2. Hasil gabungan</h2>
      <p class="note" id="hasilKosong">Belum ada analisis pada sesi ini. Unggah satu foto lalu klik Analisis foto.</p>
      <div id="hasil" style="display:none">
        <div class="rekom-box" id="rekomBox">
          <div class="rekom-label">Rekomendasi tindakan</div>
          <div id="rekom">—</div>
          <p id="alasan">—</p>
        </div>
        <div class="kv-row">
          <span>Jenis plastik <span class="badge stub" id="badgeJenisHasil">STUB</span></span>
          <b id="rJenis">—</b>
        </div>
        <div class="kv-row">
          <span>Kontaminasi visual <span class="badge nyata" id="badgeKontamHasil">MODEL NYATA</span></span>
          <b id="rKontam">—</b>
        </div>
        <div class="bar-wrap">
          <div class="bar-head"><span>Skor bersih</span><span id="sBersih">0,00</span></div>
          <div class="bar"><i id="bBersih"></i></div>
        </div>
        <div class="bar-wrap">
          <div class="bar-head"><span>Skor terkontaminasi</span><span id="sKotor">0,00</span></div>
          <div class="bar kotor"><i id="bKotor"></i></div>
        </div>
        <p class="note" id="metaModelHasil">Model kontaminasi: MobileNetV3-Large full fine-tuning (MMoRWaD test acc 0,7333; macro-F1 0,6520; recall kotor 0,5172).</p>
      </div>
    </div>

    <div class="card">
      <h2>3. Ringkasan dan tabel audit sampah</h2>
      <div class="stats-grid" id="stats"></div>
      <div style="overflow-x:auto">
        <table>
          <thead>
            <tr>
              <th>Waktu</th>
              <th>File</th>
              <th>Jenis</th>
              <th>Kontaminasi</th>
              <th>Skor kotor</th>
              <th>Keyakinan</th>
              <th>Rekomendasi</th>
            </tr>
          </thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
      <p class="kosong" id="tabelKosong">Belum ada baris audit tercatat.</p>
      <div class="actions">
        <span class="note" style="margin:0">Data disimpan lokal ke <code>data/audit.csv</code> (satu pengguna).</span>
        <a class="btn" href="/api/export.csv">Ekspor CSV</a>
      </div>
    </div>

    <div class="card">
      <h2>4. Keterbatasan sistem (wajib dibaca sebelum demo)</h2>
      <ul class="limit-list">
        <li><b>Deteksi visual saja:</b> hanya mengenali sisa makanan/minuman, noda minyak/saus, atau cairan yang terlihat dari foto. Bau, isi botol tertutup, dan kontaminasi kimia tidak terdeteksi.</li>
        <li><b>Beda domain terukur:</b> model kontaminasi dilatih pada satu sumber terkontrol (MMoRWaD, test internal 73,3%). Uji eksternal 80 crop TACO turun ke 53,7%–56,2%, sehingga performa di kantin Indonesia belum terbukti.</li>
        <li><b>Jebakan tutup botol:</b> pada data latih MMoRWaD, kemasan bertutup 42,7% kotor dibanding tanpa tutup 13,2%, sehingga akurasi kemasan bertutup lebih rendah sekitar 10 poin.</li>
        <li><b>Status model jenis:</b> bila label chip menunjukkan STUB/MANUAL, rekomendasi hanya sebaik input manual jenisnya sampai bobot Zidan dipasang.</li>
        <li><b>Bukan pemilahan otomatis:</b> tidak ada aktuator fisik; petugas tetap memutuskan dan memindahkan kemasan ke wadah.</li>
      </ul>
      <div class="money-note">
        <b>Mengapa nilai jual rupiah tidak ditampilkan?</b> Dashboard ini sengaja tidak menghitung estimasi pendapatan rupiah karena data harga beli pengepul mitra lokal, massa rata-rata per kemasan, dan volume lokasi sasaran belum diukur langsung. Menghitung rupiah tanpa data mitra akan menghasilkan angka perkiraan tanpa dasar.
      </div>
    </div>
  </section>
</main>

<script>
const $ = id => document.getElementById(id);
const fmt = n => Number(n).toFixed(2).replace('.', ',');
const pct = (a, b) => b ? ((a * 100) / b).toFixed(1).replace('.', ',') + '%' : '0,0%';
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));

let selectedFile = null;

function setFile(f) {
  if (!f) return;
  selectedFile = f;
  $('preview').src = URL.createObjectURL(f);
  $('preview').style.display = 'block';
  $('dropzone').querySelector('strong').textContent = 'Foto dipilih: ' + f.name;
}

const dz = $('dropzone');
dz.addEventListener('click', () => $('foto').click());
dz.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); $('foto').click(); } });
$('foto').addEventListener('change', e => setFile(e.target.files[0]));
dz.addEventListener('dragover', e => { e.preventDefault(); dz.classList.add('drag'); });
dz.addEventListener('dragleave', () => dz.classList.remove('drag'));
dz.addEventListener('drop', e => {
  e.preventDefault();
  dz.classList.remove('drag');
  if (e.dataTransfer.files.length) setFile(e.dataTransfer.files[0]);
});

$('ambang').addEventListener('input', e => {
  const v = fmt(e.target.value);
  $('ambangVal').textContent = v;
  $('chipAmbang').textContent = 'Ambang: ' + v;
});

async function muatHealth() {
  try {
    const h = await (await fetch('/api/health')).json();
    const ck = $('chipKontam'), cj = $('chipJenis');
    if (h.model_kontaminasi.nyata) {
      ck.textContent = 'Kontaminasi: MODEL NYATA';
      ck.className = 'chip chip-nyata';
      $('badgeKontamHasil').textContent = 'MODEL NYATA';
      $('badgeKontamHasil').className = 'badge nyata';
    } else {
      ck.textContent = 'Kontaminasi: BELUM TERMUAT';
      ck.className = 'chip chip-gagal';
      $('kirim').disabled = true;
      $('status').textContent = 'Model kontaminasi belum dimuat (file bobot .pt tidak ditemukan di mesin ini). Upload foto dinonaktifkan agar tidak menampilkan prediksi palsu.';
    }
    if (h.model_jenis.nyata) {
      cj.textContent = 'Jenis: MODEL NYATA';
      cj.className = 'chip chip-nyata';
      $('badgeJenisInput').textContent = 'MODEL NYATA';
      $('badgeJenisInput').className = 'badge nyata';
      $('badgeJenisHasil').textContent = 'MODEL NYATA';
      $('badgeJenisHasil').className = 'badge nyata';
      $('jenis').disabled = true;
      $('jenisNote').textContent = 'Model jenis nyata terpasang. Dropdown manual dinonaktifkan.';
    } else {
      cj.textContent = 'Jenis: STUB / MANUAL';
      cj.className = 'chip chip-stub';
    }
  } catch (e) {
    $('chipKontam').textContent = 'Kontaminasi: ERROR';
    $('chipKontam').className = 'chip chip-gagal';
  }
}

async function muatAudit() {
  const rows = await (await fetch('/api/audit')).json();
  const total = rows.length;
  const count = { PET_BERSIH: 0, CUCI_DULU: 0, RESIDU: 0, PERIKSA_MANUAL: 0 };
  let kotorCount = 0;
  rows.forEach(r => {
    if (count[r.rekomendasi] !== undefined) count[r.rekomendasi]++;
    if (r.kontaminasi === 'terkontaminasi') kotorCount++;
  });
  $('stats').innerHTML =
    `<div class="stat"><b>${total}</b><span>Total audit</span><small>${pct(total, total)}</small></div>` +
    `<div class="stat"><b>${kotorCount}</b><span>Terkontaminasi</span><small>${pct(kotorCount, total)}</small></div>` +
    ['PET_BERSIH', 'CUCI_DULU', 'RESIDU', 'PERIKSA_MANUAL'].map(k =>
      `<div class="stat"><b>${count[k]}</b><span>${k}</span><small>${pct(count[k], total)}</small></div>`
    ).join('');

  $('tbody').innerHTML = rows.slice().reverse().map(r => {
    const tagJenis = (r.jenis_sumber || '').startsWith('model_jenis_nyata') ? r.jenis_plastik : r.jenis_plastik + ' (stub)';
    return `<tr>
      <td>${esc((r.waktu || '').replace('T', ' ').slice(0, 19))}</td>
      <td>${esc(r.nama_file)}</td>
      <td>${esc(tagJenis)}</td>
      <td>${esc(r.kontaminasi)}</td>
      <td>${r.skor_terkontaminasi !== '' ? fmt(r.skor_terkontaminasi) : '—'}</td>
      <td>${r.keyakinan !== '' ? fmt(r.keyakinan) : '—'}</td>
      <td><b>${esc(r.rekomendasi)}</b></td>
    </tr>`;
  }).join('');
  $('tabelKosong').style.display = total ? 'none' : 'block';
}

$('kirim').addEventListener('click', async () => {
  if (!selectedFile) {
    $('status').textContent = 'Pilih atau seret satu foto dulu.';
    return;
  }
  $('kirim').disabled = true;
  $('status').textContent = 'Menganalisis foto...';
  const fd = new FormData();
  fd.append('file', selectedFile);
  fd.append('jenis_stub', $('jenis').value);
  fd.append('ambang', $('ambang').value);
  try {
    const r = await fetch('/api/predict', { method: 'POST', body: fd });
    const d = await r.json();
    if (!r.ok) throw new Error(d.error || ('HTTP ' + r.status));
    $('hasilKosong').style.display = 'none';
    $('hasil').style.display = 'block';
    $('rekomBox').className = 'rekom-box st-' + d.rekomendasi;
    $('rekom').textContent = d.rekomendasi;
    $('alasan').textContent = d.alasan;
    $('rJenis').textContent = d.jenis_nyata
      ? `${d.jenis_plastik} (${fmt(d.jenis_keyakinan)})`
      : `${d.jenis_plastik} (stub/manual)`;
    $('rKontam').textContent = `${d.kontaminasi} (${fmt(d.keyakinan)})`;
    $('sBersih').textContent = fmt(d.skor.bersih);
    $('sKotor').textContent = fmt(d.skor.terkontaminasi);
    $('bBersih').style.width = (d.skor.bersih * 100) + '%';
    $('bKotor').style.width = (d.skor.terkontaminasi * 100) + '%';
    $('status').textContent = 'Tercatat ke tabel audit (' + d.waktu.replace('T', ' ').slice(0, 19) + ').';
    muatAudit();
  } catch (e) {
    $('status').textContent = 'Gagal: ' + e.message;
  }
  muatHealth();
  if ($('chipKontam').classList.contains('chip-nyata')) $('kirim').disabled = false;
});

muatHealth();
muatAudit();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif self.path == "/api/health":
            self.send_json({
                "status": "ok" if _model else "model_kontaminasi_belum_termuat",
                "ambang_default": DEFAULT_THRESHOLD,
                "model_kontaminasi": {
                    "nyata": _model is not None,
                    "path": str(MODEL_PATH),
                    "arsitektur": "MobileNetV3-Large full fine-tuning",
                    "kelas": _classes,
                    "test_acc": 0.7333,
                    "test_macro_f1": 0.6520,
                    "recall_terkontaminasi": 0.5172,
                    "error": _model_err,
                },
                "model_jenis": {
                    "nyata": _jenis_model is not None,
                    "path": str(JENIS_MODEL_PATH),
                    "status": "MODEL NYATA" if _jenis_model else "STUB — bobot Zidan belum terpasang",
                    "kelas": _jenis_classes,
                    "test_acc_dilaporkan": 0.839,
                    "error": _jenis_err,
                },
            })
        elif self.path == "/api/audit":
            self.send_json(audit_read())
        elif self.path == "/api/export.csv":
            buf = io.StringIO()
            w = csv.DictWriter(buf, fieldnames=CSV_FIELDS)
            w.writeheader()
            w.writerows(audit_read())
            body = buf.getvalue().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=ecosort-audit.csv")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_json({"error": "tidak ditemukan"}, 404)

    def do_POST(self):
        if self.path != "/api/predict":
            return self.send_json({"error": "tidak ditemukan"}, 404)
        if _model is None:
            return self.send_json({"error": f"model kontaminasi belum dimuat: {_model_err}"}, 503)
        try:
            length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return self.send_json({"error": "Content-Length tidak valid"}, 400)
        body = self.rfile.read(length)
        fields, (filename, data) = parse_multipart(body, self.headers.get("Content-Type", ""))
        if not data:
            return self.send_json({"error": "file foto kosong / field 'file' tidak ada"}, 400)
        jenis_stub = fields.get("jenis_stub", "PET")
        if normalize_jenis(jenis_stub) not in JENIS_UI_OPTIONS:
            return self.send_json({"error": f"jenis_stub harus salah satu {JENIS_UI_OPTIONS}"}, 400)
        try:
            ambang = min(0.99, max(0.01, float(fields.get("ambang", DEFAULT_THRESHOLD))))
            label, skor, keyakinan = predict_contamination(data)
            info_jenis = predict_jenis(data, jenis_stub=jenis_stub)
        except Exception as e:
            return self.send_json({"error": f"foto tidak terbaca: {e}"}, 400)

        rekomendasi, alasan = recommend(
            info_jenis["jenis"], label, keyakinan, ambang,
            jenis_keyakinan=info_jenis["skor_keyakinan"],
        )
        try:
            from zoneinfo import ZoneInfo
            tz = ZoneInfo("Asia/Jakarta")
        except Exception:
            tz = timezone.utc
        row = {
            "waktu": datetime.now(tz).isoformat(timespec="seconds"),
            "nama_file": Path(filename or "upload").name,
            "jenis_plastik": info_jenis["jenis"],
            "jenis_sumber": info_jenis["sumber"],
            "jenis_keyakinan": "" if info_jenis["skor_keyakinan"] is None else info_jenis["skor_keyakinan"],
            "kontaminasi": label,
            "skor_bersih": skor.get("bersih", ""),
            "skor_terkontaminasi": skor.get("terkontaminasi", ""),
            "keyakinan": keyakinan,
            "ambang": ambang,
            "rekomendasi": rekomendasi,
            "alasan": alasan,
        }
        audit_append(row)
        self.send_json({
            **row,
            "skor": skor,
            "kontaminasi_json": {
                "kontaminasi": {
                    "status": label.upper(),
                    "skor_keyakinan": keyakinan,
                }
            },
            "skor_jenis": info_jenis["skor_semua"],
            "jenis_nyata": info_jenis["nyata"],
            "kontaminasi_nyata": True,
        })


def selftest():
    global AUDIT_CSV
    cases = [
        ("PET", "bersih", 0.90, 0.70, None, "PET_BERSIH"),
        ("PET", "terkontaminasi", 0.90, 0.70, None, "CUCI_DULU"),
        ("non-plastik", "bersih", 0.90, 0.70, None, "RESIDU"),
        ("non_plastik", "bersih", 0.90, 0.70, None, "RESIDU"),
        ("PET", "bersih", 0.55, 0.70, None, "PERIKSA_MANUAL"),
        ("PET", "bersih", 0.90, 0.70, 0.60, "PERIKSA_MANUAL"),
        ("HDPE", "bersih", 0.90, 0.70, None, "RESIDU"),
        ("PP", "terkontaminasi", 0.90, 0.70, None, "CUCI_DULU"),
    ]
    for jenis, kontam, yakin, amb, jy, harap in cases:
        got, _ = recommend(jenis, kontam, yakin, amb, jenis_keyakinan=jy)
        assert got == harap, (jenis, kontam, yakin, jy, got, harap)

    # Cek kontrak stub predict_jenis tanpa bobot Zidan
    stub_res = predict_jenis(b"", jenis_stub="HDPE")
    assert stub_res["nyata"] is False and stub_res["jenis"] == "HDPE" and stub_res["skor_keyakinan"] is None, stub_res

    # Cek parse_multipart
    boundary = "----TestBoundary"
    mp_body = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"jenis_stub\"\r\n\r\nPET\r\n"
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"uji.jpg\"\r\n"
        f"Content-Type: image/jpeg\r\n\r\nFAKEJPEG\r\n--{boundary}--\r\n"
    ).encode()
    fields, (fn, fdata) = parse_multipart(mp_body, f"multipart/form-data; boundary={boundary}")
    assert fields.get("jenis_stub") == "PET" and fn == "uji.jpg" and fdata == b"FAKEJPEG", (fields, fn, fdata)

    # Cek audit_append / audit_read pada file sementara
    orig_csv = AUDIT_CSV
    with tempfile.TemporaryDirectory() as td:
        AUDIT_CSV = Path(td) / "audit.csv"
        audit_append({
            "waktu": "2026-12-24T12:00:00+07:00",
            "nama_file": "uji.jpg",
            "jenis_plastik": "PET",
            "jenis_sumber": "STUB/manual — bukan prediksi model Zidan",
            "jenis_keyakinan": "",
            "kontaminasi": "bersih",
            "skor_bersih": 0.5876,
            "skor_terkontaminasi": 0.4124,
            "keyakinan": 0.5876,
            "ambang": 0.70,
            "rekomendasi": "PERIKSA_MANUAL",
            "alasan": "uji",
        })
        rows = audit_read()
        assert len(rows) == 1 and rows[0]["rekomendasi"] == "PERIKSA_MANUAL", rows
    AUDIT_CSV = orig_csv

    # Pastikan tidak ada emoji atau gradien terlarang di HTML
    for forbidden in ("linear-gradient", "radial-gradient", "backdrop-filter"):
        assert forbidden not in HTML, f"Ditemukan gaya terlarang: {forbidden}"

    print(f"selftest OK: {len(cases)} kasus rekomendasi, kontrak stub jenis, multipart, CSV round-trip, dan cek UI datar.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        selftest()
        sys.exit(0)
    load_model()
    load_jenis_model()
    print(f"EcoSort dashboard: http://{a.host}:{a.port}  (Ctrl+C berhenti)", flush=True)
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
