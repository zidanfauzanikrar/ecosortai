#!/usr/bin/env python3
"""EcoSort AI — Waste Audit Dashboard (Orang 2: kontaminasi + dashboard).

NYATA : model kontaminasi MobileNetV3-Large full fine-tuning
        (../best_kontaminasi_full.pt, test acc 0,7333) dimuat & dijalankan di sini.
STUB  : model jenis plastik (PET/HDPE/PP/non-plastik, punya Zidan, test acc 0,839)
        bobotnya TIDAK tersedia lokal. Jenis di dashboard ini adalah
        input manual/stub demo — BUKAN prediksi model. Terlabel di UI & API.

Stack: stdlib http.server + PyTorch CPU + Pillow (venv ../venv). Tanpa Flask.
Jalan: ../venv/bin/python app.py [--port 8765]
"""
import argparse, csv, io, json, os, sys, threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
MODEL_PATH = Path(os.environ.get("ECOSORT_MODEL", BASE.parent / "best_kontaminasi_full.pt"))
AUDIT_CSV = Path(os.environ.get("ECOSORT_AUDIT_CSV", BASE / "data" / "audit.csv"))
DEFAULT_THRESHOLD = 0.70  # dari threshold sweep val: manual 16,2%, akurasi lolos 0,7960
JENIS_OPTIONS = ["PET", "HDPE", "PP", "non-plastik"]
CSV_FIELDS = ["waktu", "nama_file", "jenis_plastik", "jenis_sumber", "kontaminasi",
              "skor_bersih", "skor_terkontaminasi", "keyakinan", "ambang",
              "rekomendasi", "alasan"]
_lock = threading.Lock()

# ---------- logika rekomendasi (murni, bisa di-selftest) ----------
def recommend(jenis, kontaminasi, keyakinan, ambang=DEFAULT_THRESHOLD):
    """Gabungan jenis (stub/manual) + kontaminasi (model nyata) -> rekomendasi.
    Dashboard ini audit jalur PET: plastik bersih bukan PET keluar dari jalur PET."""
    if keyakinan < ambang:
        return "PERIKSA_MANUAL", f"Keyakinan kontaminasi {keyakinan:.2f} di bawah ambang {ambang:.2f}."
    if jenis == "non-plastik":
        return "RESIDU", "Bukan plastik, tidak masuk daur ulang plastik."
    if kontaminasi == "terkontaminasi":
        return "CUCI_DULU", f"{jenis} terkontaminasi: cuci sebelum masuk proses daur ulang."
    if jenis == "PET":
        return "PET_BERSIH", "PET bersih, siap masuk jalur daur ulang PET."
    return "RESIDU", f"{jenis} bersih tetapi bukan PET: pisahkan dari jalur PET (residu jalur ini)."

# ---------- model kontaminasi nyata ----------
_model, _classes, _model_err = None, ["bersih", "terkontaminasi"], None
def load_model():
    global _model, _classes, _model_err
    try:
        import torch
        from torchvision import models
        ck = torch.load(MODEL_PATH, map_location="cpu", weights_only=True)
        _classes = list(ck["classes"])
        m = models.mobilenet_v3_large(weights=None)
        m.classifier[3] = torch.nn.Linear(m.classifier[3].in_features, len(_classes))
        m.load_state_dict(ck["state_dict"]); m.eval()
        _model = m
        print(f"[model] kontaminasi NYATA dimuat: {MODEL_PATH} kelas={_classes} "
              f"epoch={ck.get('best_epoch')} val_macroF1={ck.get('val_macro_f1'):.4f}", flush=True)
    except Exception as e:  # jujur: dashboard tetap jalan, predict balas 503
        _model_err = f"{type(e).__name__}: {e}"
        print(f"[model] GAGAL dimuat ({_model_err})", file=sys.stderr, flush=True)

def predict_contamination(img_bytes):
    import torch
    from PIL import Image
    from torchvision import transforms
    img = Image.open(io.BytesIO(img_bytes)).convert("RGB")
    tf = transforms.Compose([
        transforms.Resize((224, 224)), transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])])
    with torch.no_grad():
        probs = torch.softmax(_model(tf(img).unsqueeze(0)), dim=1)[0].tolist()
    skor = {c: round(float(p), 4) for c, p in zip(_classes, probs)}
    label = max(skor, key=skor.get)
    return label, skor, skor[label]

# ---------- audit CSV ----------
def audit_append(row):
    with _lock:
        AUDIT_CSV.parent.mkdir(parents=True, exist_ok=True)
        new = not AUDIT_CSV.exists()
        with AUDIT_CSV.open("a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
            if new: w.writeheader()
            w.writerow(row)

def audit_read():
    if not AUDIT_CSV.exists(): return []
    with AUDIT_CSV.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

# ---------- multipart minimal (field teks + satu file) ----------
def parse_multipart(body, content_type):
    boundary = content_type.split("boundary=")[-1].strip().strip('"').encode()
    fields, file = {}, (None, b"")
    for part in body.split(b"--" + boundary):
        if b"\r\n\r\n" not in part: continue
        head, data = part.split(b"\r\n\r\n", 1)
        data = data[:-2] if data.endswith(b"\r\n") else data
        head = head.decode("utf-8", "replace")
        name = head.split('name="')[1].split('"')[0] if 'name="' in head else ""
        if 'filename="' in head:
            file = (head.split('filename="')[1].split('"')[0], data)
        elif name:
            fields[name] = data.decode("utf-8", "replace")
    return fields, file

HTML = r"""<!doctype html><html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>EcoSort AI — Waste Audit</title>
<style>
:root{--hijau:#14713c;--gelap:#10241a;--latar:#f4f6f2;--garis:#d8e0d4;--kuning:#b7791f;--merah:#b3261e}
*{box-sizing:border-box}body{margin:0;font-family:system-ui,Segoe UI,Roboto,sans-serif;background:var(--latar);color:var(--gelap)}
header{background:var(--gelap);color:#fff;padding:18px 24px}header h1{margin:0;font-size:22px}
header p{margin:4px 0 0;opacity:.85;font-size:13px}
main{max-width:1080px;margin:0 auto;padding:20px;display:grid;grid-template-columns:380px 1fr;gap:18px}
@media(max-width:820px){main{grid-template-columns:1fr}}
.card{background:#fff;border:1px solid var(--garis);border-radius:12px;padding:18px}
h2{font-size:16px;margin:0 0 12px}.badge{display:inline-block;font-size:11px;font-weight:700;padding:2px 8px;border-radius:99px;vertical-align:2px}
.nyata{background:#dff2e3;color:var(--hijau)}.stub{background:#fdeeda;color:var(--kuning)}
label{font-size:13px;font-weight:600;display:block;margin:14px 0 6px}
input[type=file],select{width:100%;padding:9px;border:1px solid var(--garis);border-radius:8px;background:#fff}
input[type=range]{width:100%}#preview{width:100%;border-radius:8px;margin-top:10px;display:none;max-height:260px;object-fit:contain;background:#eee}
button{background:var(--hijau);color:#fff;border:0;border-radius:8px;padding:12px 18px;font-weight:700;cursor:pointer;width:100%;margin-top:16px}
button:disabled{opacity:.5}.note{font-size:12px;color:#5a6b5f;line-height:1.5}
#rekom{font-size:30px;font-weight:800;letter-spacing:.5px;margin:6px 0}
.bar{height:14px;background:#e7ece4;border-radius:99px;overflow:hidden}.bar i{display:block;height:100%;background:var(--hijau)}
.bar.kotor i{background:var(--merah)}.row{display:flex;justify-content:space-between;font-size:13px;margin:10px 0 4px}
table{width:100%;border-collapse:collapse;font-size:12.5px}th,td{text-align:left;padding:7px 8px;border-bottom:1px solid var(--garis)}
th{background:#eef3ea}.pill{font-weight:700}.kosong{color:#5a6b5f;font-size:13px}
a.btn{display:inline-block;background:var(--gelap);color:#fff;text-decoration:none;padding:9px 14px;border-radius:8px;font-weight:700;font-size:13px}
.stats{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:12px}.stat{border:1px solid var(--garis);border-radius:10px;padding:8px 12px;font-size:12px}
.stat b{display:block;font-size:18px}
</style></head><body>
<header><h1>EcoSort AI — Waste Audit Dashboard</h1>
<p>Sustainable Industry Hack 2026 · Orang 2: deteksi kontaminasi + dashboard audit</p></header>
<main>
<section class="card"><h2>1. Upload foto sampah</h2>
<input type="file" id="foto" accept="image/*"><img id="preview" alt="pratinjau foto">
<label>Jenis plastik <span class="badge stub">STUB / INPUT MANUAL</span></label>
<select id="jenis"><option>PET</option><option>HDPE</option><option>PP</option><option>non-plastik</option></select>
<p class="note">Model jenis plastik (Zidan, test acc 0,839) bobotnya belum terpasang di sini.
Pilihan di atas <b>bukan prediksi model</b> — ini stub/demo sampai bobot Zidan diserahkan.</p>
<label>Ambang keyakinan kontaminasi: <span id="ambangVal">0,70</span></label>
<input type="range" id="ambang" min="0.50" max="0.95" step="0.05" value="0.70">
<p class="note">Di bawah ambang &rarr; <b>PERIKSA_MANUAL</b>. Default 0,70 dari threshold sweep validasi
(16,2% masuk manual, akurasi yang lolos 0,796).</p>
<button id="kirim">Analisis foto</button><p class="note" id="status"></p></section>
<section>
<div class="card"><h2>2. Hasil gabungan</h2>
<p class="note" id="hasilKosong">Belum ada analisis. Upload foto lalu klik Analisis.</p>
<div id="hasil" style="display:none">
<div id="rekom">—</div><p class="note" id="alasan"></p>
<div class="row"><span>Jenis plastik <span class="badge stub">STUB</span></span><b id="rJenis">—</b></div>
<div class="row"><span>Kontaminasi <span class="badge nyata">MODEL NYATA</span></span><b id="rKontam">—</b></div>
<div class="row"><span>Skor bersih</span><span id="sBersih"></span></div><div class="bar"><i id="bBersih"></i></div>
<div class="row"><span>Skor terkontaminasi</span><span id="sKotor"></span></div><div class="bar kotor"><i id="bKotor"></i></div>
<p class="note">Model kontaminasi: MobileNetV3-Large full fine-tuning, test acc 0,7333 (264/360),
macro-F1 0,652. Deteksi hanya kontaminasi visual dari foto.</p></div></div>
<div class="card" style="margin-top:18px"><h2>3. Tabel audit</h2>
<div class="stats" id="stats"></div>
<div style="overflow-x:auto"><table><thead><tr><th>Waktu</th><th>Jenis (stub)</th><th>Kontaminasi</th>
<th>Skor kotor</th><th>Keyakinan</th><th>Rekomendasi</th></tr></thead><tbody id="tbody"></tbody></table></div>
<p class="kosong" id="tabelKosong">Belum ada baris audit.</p>
<p><a class="btn" href="/api/export.csv">Ekspor CSV</a></p></div>
</section></main>
<script>
const $=id=>document.getElementById(id), fmt=n=>Number(n).toFixed(2).replace('.',',');
$('ambang').oninput=e=>$('ambangVal').textContent=fmt(e.target.value);
$('foto').onchange=e=>{const f=e.target.files[0];if(f){$('preview').src=URL.createObjectURL(f);$('preview').style.display='block'}};
async function muatAudit(){const rows=await(await fetch('/api/audit')).json();
 $('tbody').innerHTML=rows.slice().reverse().map(r=>`<tr><td>${r.waktu.replace('T',' ').slice(0,19)}</td>
 <td>${r.jenis_plastik}</td><td>${r.kontaminasi}</td><td>${fmt(r.skor_terkontaminasi)}</td>
 <td>${fmt(r.keyakinan)}</td><td class="pill">${r.rekomendasi}</td></tr>`).join('');
 $('tabelKosong').style.display=rows.length?'none':'block';
 const c={};rows.forEach(r=>c[r.rekomendasi]=(c[r.rekomendasi]||0)+1);
 $('stats').innerHTML=`<div class="stat"><b>${rows.length}</b>total audit</div>`+
  ['PET_BERSIH','CUCI_DULU','RESIDU','PERIKSA_MANUAL'].map(k=>`<div class="stat"><b>${c[k]||0}</b>${k}</div>`).join('');}
$('kirim').onclick=async()=>{const f=$('foto').files[0];
 if(!f){$('status').textContent='Pilih foto dulu.';return}
 $('kirim').disabled=true;$('status').textContent='Menganalisis…';
 const fd=new FormData();fd.append('file',f);fd.append('jenis_stub',$('jenis').value);fd.append('ambang',$('ambang').value);
 try{const r=await fetch('/api/predict',{method:'POST',body:fd});const d=await r.json();
  if(!r.ok)throw new Error(d.error||r.status);
  $('hasilKosong').style.display='none';$('hasil').style.display='block';
  $('rekom').textContent=d.rekomendasi;$('alasan').textContent=d.alasan;
  $('rJenis').textContent=d.jenis_plastik+' (stub/manual)';$('rKontam').textContent=d.kontaminasi;
  $('sBersih').textContent=fmt(d.skor.bersih);$('sKotor').textContent=fmt(d.skor.terkontaminasi);
  $('bBersih').style.width=(d.skor.bersih*100)+'%';$('bKotor').style.width=(d.skor.terkontaminasi*100)+'%';
  $('status').textContent='Tercatat ke tabel audit '+d.waktu.replace('T',' ').slice(0,19)+'.';
  muatAudit();
 }catch(e){$('status').textContent='Gagal: '+e.message}
 $('kirim').disabled=false;};
muatAudit();
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        elif self.path == "/api/health":
            self.send_json({"status": "ok" if _model else "model_gagal",
                "model_kontaminasi": {"nyata": _model is not None, "path": str(MODEL_PATH),
                    "arsitektur": "MobileNetV3-Large full fine-tuning", "kelas": _classes,
                    "test_acc": 0.7333, "error": _model_err},
                "model_jenis": {"nyata": False, "status": "STUB — bobot Zidan belum terpasang",
                    "kelas": JENIS_OPTIONS, "test_acc_dilaporkan": 0.839}})
        elif self.path == "/api/audit":
            self.send_json(audit_read())
        elif self.path == "/api/export.csv":
            buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=CSV_FIELDS)
            w.writeheader(); w.writerows(audit_read())
            body = buf.getvalue().encode()
            self.send_response(200); self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=ecosort-audit.csv")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        else:
            self.send_json({"error": "tidak ditemukan"}, 404)
    def do_POST(self):
        if self.path != "/api/predict":
            return self.send_json({"error": "tidak ditemukan"}, 404)
        if _model is None:
            return self.send_json({"error": f"model kontaminasi gagal dimuat: {_model_err}"}, 503)
        body = self.rfile.read(int(self.headers.get("Content-Length", 0)))
        fields, (filename, data) = parse_multipart(body, self.headers.get("Content-Type", ""))
        if not data:
            return self.send_json({"error": "file foto kosong / field 'file' tidak ada"}, 400)
        jenis = fields.get("jenis_stub", "PET")
        if jenis not in JENIS_OPTIONS:
            return self.send_json({"error": f"jenis_stub harus salah satu {JENIS_OPTIONS}"}, 400)
        try:
            ambang = min(0.99, max(0.01, float(fields.get("ambang", DEFAULT_THRESHOLD))))
            label, skor, keyakinan = predict_contamination(data)
        except Exception as e:
            return self.send_json({"error": f"foto tidak terbaca: {e}"}, 400)
        rekomendasi, alasan = recommend(jenis, label, keyakinan, ambang)
        try:
            from zoneinfo import ZoneInfo; tz = ZoneInfo("Asia/Jakarta")
        except Exception:
            tz = timezone.utc
        row = {"waktu": datetime.now(tz).isoformat(timespec="seconds"),
               "nama_file": Path(filename or "upload").name, "jenis_plastik": jenis,
               "jenis_sumber": "STUB/manual — bukan prediksi model Zidan",
               "kontaminasi": label, "skor_bersih": skor.get("bersih", ""),
               "skor_terkontaminasi": skor.get("terkontaminasi", ""),
               "keyakinan": keyakinan, "ambang": ambang,
               "rekomendasi": rekomendasi, "alasan": alasan}
        audit_append(row)
        self.send_json({**row, "skor": skor, "jenis_nyata": False, "kontaminasi_nyata": True})

def selftest():
    cases = [("PET","bersih",0.9,"PET_BERSIH"), ("PET","terkontaminasi",0.9,"CUCI_DULU"),
             ("non-plastik","bersih",0.9,"RESIDU"), ("PET","bersih",0.55,"PERIKSA_MANUAL"),
             ("HDPE","bersih",0.9,"RESIDU"), ("HDPE","terkontaminasi",0.9,"CUCI_DULU")]
    for jenis, kontam, yakin, harap in cases:
        got, _ = recommend(jenis, kontam, yakin, 0.70)
        assert got == harap, (jenis, kontam, yakin, got, harap)
    print(f"selftest OK: {len(cases)} kasus rekomendasi")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1"); ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest: selftest(); sys.exit(0)
    load_model()
    print(f"EcoSort dashboard: http://{a.host}:{a.port}  (Ctrl+C berhenti)", flush=True)
    ThreadingHTTPServer((a.host, a.port), Handler).serve_forever()
