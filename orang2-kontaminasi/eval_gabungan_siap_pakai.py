#!/usr/bin/env python3
"""EcoSort AI — Evaluasi Gabungan Siap Pakai (Tugas 3: menuju TKT 4).

Tujuan:
- Menguji dua model MobileNetV3-Large secara berurutan pada 100 sampel uji eksternal
  (uji-eksternal/{PET,HDPE,PP,non_plastik}):
  1) Model jenis plastik (Orang 1 / Zidan: best_jenis.pt, 4 kelas)
  2) Model kontaminasi visual (Orang 2: best_kontaminasi_full.pt, 2 kelas)
- Menghasilkan CSV baris per gambar, JSON ringkasan, dan laporan TXT jujur.

Keamanan & Kejujuran:
- Pemuatan bobot PyTorch WAJIB memakai weights_only=True (tidak ada fallback tidak aman).
- Bila bobot atau folder foto tidak tersedia, skrip berhenti jujur dengan kode keluar 2
  (tidak menghasilkan prediksi palsu atau menebak acak).
- Pada 100 sampel uji eksternal, label kontaminasi resmi TIDAK tersedia -> yang dilaporkan
  untuk kontaminasi hanyalah DISTRIBUSI prediksi & keyakinan (BUKAN akurasi).
  Akurasi/macro-F1 & confusion matrix HANYA dihitung untuk 4 label jenis yang diketahui.
- Opsional: bila --taco-dir diberikan (struktur bersih/ & terkontaminasi/), akurasi
  kontaminasi TACO dilaporkan terpisah (tanpa mencampur versi lama 44 crop).

Contoh pakai (di laptop yang memiliki PyTorch + kedua file .pt):
  python3 eval_gabungan_siap_pakai.py \\
    --data-dir ./uji-eksternal \\
    --jenis-model ./best_jenis.pt \\
    --kontaminasi-model ./best_kontaminasi_full.pt \\
    --threshold 0.70 \\
    --out-dir ./hasil-eval-gabungan

Uji logika murni tanpa bobot .pt:
  python3 eval_gabungan_siap_pakai.py --selftest
"""
import argparse
import csv
import json
import sys
import tempfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

JENIS_CLASSES_DEFAULT = ["HDPE", "PET", "PP", "non_plastik"]
KONTAM_CLASSES_DEFAULT = ["bersih", "terkontaminasi"]
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]
INPUT_SIZE = (224, 224)
IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def normalize_jenis(val: str) -> str:
    v = (val or "").strip()
    if v in ("non_plastik", "non-plastik"):
        return "non_plastik"
    return v


def recommend(jenis: str, kontaminasi: str, kontam_conf: float, ambang: float, jenis_conf=None):
    """Aturan gabungan jalur PET — selaras dengan dashboard/app.py."""
    jn = normalize_jenis(jenis)
    if kontam_conf < ambang:
        return "PERIKSA_MANUAL", f"Keyakinan kontaminasi {kontam_conf:.2f} < {ambang:.2f}"
    if jenis_conf is not None and jenis_conf < ambang:
        return "PERIKSA_MANUAL", f"Keyakinan jenis {jenis_conf:.2f} < {ambang:.2f}"
    if jn == "non_plastik":
        return "RESIDU", "Bukan plastik."
    if kontaminasi == "terkontaminasi":
        return "CUCI_DULU", f"{jn} terkontaminasi visual."
    if jn == "PET":
        return "PET_BERSIH", "PET bersih visual."
    return "RESIDU", f"{jn} bersih tetapi bukan PET (keluar jalur PET)."


def status_with_threshold(label: str, conf: float, ambang: float) -> str:
    if conf < ambang:
        return "PERIKSA_MANUAL"
    return "BERSIH" if label == "bersih" else "TERKONTAMINASI"


def compute_multiclass_metrics(y_true, y_pred, labels):
    """Hitung akurasi, precision/recall/F1 per kelas, macro-F1, dan confusion matrix."""
    n = len(y_true)
    if n == 0:
        return {"n": 0, "accuracy": 0.0, "macro_f1": 0.0, "per_class": {}, "confusion_matrix": {}}
    correct = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    cm = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        if t in cm and p in cm[t]:
            cm[t][p] += 1
    per_class = {}
    f1s = []
    for cls in labels:
        tp = cm[cls][cls]
        fp = sum(cm[t][cls] for t in labels if t != cls)
        fn = sum(cm[cls][p] for p in labels if p != cls)
        support = sum(cm[cls].values())
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        per_class[cls] = {
            "precision": round(prec, 4),
            "recall": round(rec, 4),
            "f1": round(f1, 4),
            "support": support,
        }
        if support > 0:
            f1s.append(f1)
    return {
        "n": n,
        "correct": correct,
        "accuracy": round(correct / n, 4),
        "macro_f1": round(sum(f1s) / len(f1s), 4) if f1s else 0.0,
        "per_class": per_class,
        "confusion_matrix": cm,
    }


def summarize_rows(rows, ambang: float):
    """Ringkas hasil evaluasi gabungan tanpa mengarang metrik yang tidak berlabel."""
    ext_rows = [r for r in rows if r["sumber"] == "uji_eksternal_100"]
    jenis_metrics = compute_multiclass_metrics(
        [r["kelas_asli"] for r in ext_rows],
        [r["jenis_pred"] for r in ext_rows],
        JENIS_CLASSES_DEFAULT,
    )
    kontam_dist_per_kelas = {}
    for cls in JENIS_CLASSES_DEFAULT:
        sub = [r for r in ext_rows if r["kelas_asli"] == cls]
        if not sub:
            continue
        c = Counter(r["kontam_status_ambang"] for r in sub)
        avg_conf = sum(r["kontam_keyakinan"] for r in sub) / len(sub)
        kontam_dist_per_kelas[cls] = {
            "n": len(sub),
            "BERSIH": c["BERSIH"],
            "TERKONTAMINASI": c["TERKONTAMINASI"],
            "PERIKSA_MANUAL": c["PERIKSA_MANUAL"],
            "rata_keyakinan": round(avg_conf, 4),
        }
    rec_dist = dict(Counter(r["rekomendasi"] for r in ext_rows))
    kontam_total = dict(Counter(r["kontam_status_ambang"] for r in ext_rows))

    summary = {
        "dibuat_utc": datetime.now(timezone.utc).isoformat(),
        "ambang_periksa_manual": ambang,
        "n_uji_eksternal": len(ext_rows),
        "catatan_kejujuran": (
            "Model jenis dievaluasi akurasi/macro-F1 terhadap folder kelas asli (bukan label "
            "kontaminasi). Model kontaminasi pada uji eksternal hanya dilaporkan DISTRIBUSI "
            "prediksi karena tidak ada label kontaminasi resmi."
        ),
        "model_jenis_argmax": jenis_metrics,
        "distribusi_kontaminasi_ambang": {
            "total": kontam_total,
            "per_kelas": kontam_dist_per_kelas,
        },
        "distribusi_rekomendasi_gabungan": rec_dist,
    }

    taco_rows = [r for r in rows if r["sumber"] == "taco_terlabel_manual"]
    if taco_rows:
        taco_metrics = compute_multiclass_metrics(
            [r["label_kontam_manual"] for r in taco_rows],
            [r["kontam_pred_argmax"] for r in taco_rows],
            KONTAM_CLASSES_DEFAULT,
        )
        taco_dist = dict(Counter(r["kontam_status_ambang"] for r in taco_rows))
        summary["taco_kontaminasi_manual"] = {
            "argmax": taco_metrics,
            "distribusi_ambang": taco_dist,
            "catatan": "Label manual satu penilai; periksa bersih_benar bersama recall_kotor.",
        }
    return summary


def format_report_txt(summary: dict) -> str:
    lines = [
        "HASIL EVALUASI GABUNGAN DUA MODEL — ECOSORT AI (MENUJU TKT 4)",
        f"Waktu UTC : {summary['dibuat_utc']}",
        f"Ambang    : {summary['ambang_periksa_manual']:.2f} (PERIKSA_MANUAL bila keyakinan < ambang)",
        "",
        "LABEL JUJUR",
        f"- {summary['catatan_kejujuran']}",
        "",
        f"1) MODEL JENIS PLASTIK (uji eksternal n = {summary['n_uji_eksternal']}, argmax)",
    ]
    jm = summary["model_jenis_argmax"]
    lines.append(f"   Akurasi  : {jm.get('correct', 0)}/{jm['n']} = {jm['accuracy']:.4f}")
    lines.append(f"   Macro-F1 : {jm['macro_f1']:.4f}")
    for cls, m in jm.get("per_class", {}).items():
        lines.append(
            f"   - {cls:12s}: P={m['precision']:.4f}  R={m['recall']:.4f}  F1={m['f1']:.4f}  (n={m['support']})"
        )
    lines.append("")
    lines.append("2) DISTRIBUSI PREDIKSI KONTAMINASI (TANPA LABEL RESMI — BUKAN AKURASI)")
    for cls, d in summary["distribusi_kontaminasi_ambang"]["per_kelas"].items():
        lines.append(
            f"   - {cls:12s}: B={d['BERSIH']}  T={d['TERKONTAMINASI']}  Manual={d['PERIKSA_MANUAL']} "
            f"(n={d['n']}, rata yakin={d['rata_keyakinan']:.3f})"
        )
    tot = summary["distribusi_kontaminasi_ambang"]["total"]
    lines.append(
        f"   - TOTAL       : B={tot.get('BERSIH', 0)}  T={tot.get('TERKONTAMINASI', 0)}  "
        f"Manual={tot.get('PERIKSA_MANUAL', 0)}"
    )
    lines.append("")
    lines.append("3) DISTRIBUSI REKOMENDASI GABUNGAN")
    for k in ["PET_BERSIH", "CUCI_DULU", "RESIDU", "PERIKSA_MANUAL"]:
        lines.append(f"   - {k:15s}: {summary['distribusi_rekomendasi_gabungan'].get(k, 0)}")
    if "taco_kontaminasi_manual" in summary:
        tm = summary["taco_kontaminasi_manual"]["argmax"]
        b_rec = tm["per_class"]["bersih"]
        k_rec = tm["per_class"]["terkontaminasi"]
        lines.extend([
            "",
            f"4) AKURASI KONTAMINASI TACO MANUAL (n = {tm['n']}, argmax)",
            f"   Akurasi        : {tm['correct']}/{tm['n']} = {tm['accuracy']:.4f} | Macro-F1={tm['macro_f1']:.4f}",
            f"   Bersih benar   : {tm['confusion_matrix']['bersih']['bersih']}/{b_rec['support']} (R={b_rec['recall']:.4f})",
            f"   Recall kotor   : {tm['confusion_matrix']['terkontaminasi']['terkontaminasi']}/{k_rec['support']} (R={k_rec['recall']:.4f})",
            f"   Distribusi amb : {summary['taco_kontaminasi_manual']['distribusi_ambang']}",
        ])
    lines.append("")
    return "\n".join(lines)


def write_outputs(rows, summary, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / "evaluasi_gabungan_detail.csv"
    json_path = out_dir / "evaluasi_gabungan_ringkasan.json"
    txt_path = out_dir / "HASIL-EVALUASI-GABUNGAN.txt"
    fields = list(rows[0].keys()) if rows else []
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    json_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    report_txt = format_report_txt(summary)
    txt_path.write_text(report_txt, encoding="utf-8")
    return csv_path, json_path, txt_path, report_txt


def load_mobilenet_checkpoint(model_path: Path, default_classes, torch, models):
    """Muat bobot MobileNetV3-Large secara aman dengan weights_only=True."""
    ck = torch.load(model_path, map_location="cpu", weights_only=True)
    if isinstance(ck, dict) and "state_dict" in ck:
        state_dict = ck["state_dict"]
        classes = list(ck.get("classes", default_classes))
    else:
        state_dict = ck
        classes = list(default_classes)
    m = models.mobilenet_v3_large(weights=None)
    m.classifier[3] = torch.nn.Linear(m.classifier[3].in_features, len(classes))
    m.load_state_dict(state_dict)
    m.eval()
    return m, classes


def run_eval(args):
    data_dir = Path(args.data_dir)
    jenis_path = Path(args.jenis_model)
    kontam_path = Path(args.kontaminasi_model)
    for label, p in [("data-dir", data_dir), ("jenis-model", jenis_path), ("kontaminasi-model", kontam_path)]:
        if not p.exists():
            print(f"[ERROR] {label} tidak ditemukan: {p}", file=sys.stderr)
            print("Tidak ada tebakan palsu yang dihasilkan. Sediakan berkas lalu jalankan ulang.", file=sys.stderr)
            return 2

    try:
        import torch
        from PIL import Image, ImageOps
        from torchvision import models, transforms
    except ImportError as exc:
        print(f"[ERROR] Paket Python belum lengkap ({exc}). Pasang: torch, torchvision, pillow.", file=sys.stderr)
        return 2

    try:
        jenis_model, jenis_classes = load_mobilenet_checkpoint(
            jenis_path,
            [c.strip() for c in args.jenis_classes.split(",") if c.strip()],
            torch,
            models,
        )
        kontam_model, kontam_classes = load_mobilenet_checkpoint(
            kontam_path,
            KONTAM_CLASSES_DEFAULT,
            torch,
            models,
        )
    except Exception as exc:
        print(
            f"[ERROR] Gagal memuat checkpoint secara aman (weights_only=True): {type(exc).__name__}: {exc}\n"
            "Ekspor ulang state_dict murni (tensor saja) sebelum menjalankan evaluasi.",
            file=sys.stderr,
        )
        return 2

    tf = transforms.Compose([
        transforms.Resize(INPUT_SIZE),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    def infer(img_path: Path, model, classes):
        img = ImageOps.exif_transpose(Image.open(img_path)).convert("RGB")
        x = tf(img).unsqueeze(0)
        with torch.no_grad():
            probs = torch.softmax(model(x), dim=1)[0].tolist()
        scores = {c: float(p) for c, p in zip(classes, probs)}
        best = max(scores, key=scores.get)
        return best, scores, scores[best]

    rows = []
    for cls in JENIS_CLASSES_DEFAULT:
        cls_dir = data_dir / cls
        if not cls_dir.is_dir():
            print(f"[WARN] Folder kelas tidak ditemukan (dilewati): {cls_dir}", file=sys.stderr)
            continue
        imgs = sorted(p for p in cls_dir.iterdir() if p.suffix.lower() in IMG_EXTS)
        for img_path in imgs:
            j_pred, j_scores, j_conf = infer(img_path, jenis_model, jenis_classes)
            k_pred, k_scores, k_conf = infer(img_path, kontam_model, kontam_classes)
            k_status = status_with_threshold(k_pred, k_conf, args.threshold)
            rek, alasan = recommend(j_pred, k_pred, k_conf, args.threshold, jenis_conf=j_conf)
            rows.append({
                "sumber": "uji_eksternal_100",
                "kelas_asli": cls,
                "label_kontam_manual": "",
                "file": img_path.name,
                "jenis_pred": normalize_jenis(j_pred),
                "jenis_keyakinan": round(j_conf, 4),
                "kontam_pred_argmax": k_pred,
                "kontam_p_bersih": round(k_scores.get("bersih", 0.0), 4),
                "kontam_p_terkontaminasi": round(k_scores.get("terkontaminasi", 0.0), 4),
                "kontam_keyakinan": round(k_conf, 4),
                "kontam_status_ambang": k_status,
                "rekomendasi": rek,
                "alasan": alasan,
            })

    if args.taco_dir:
        taco_dir = Path(args.taco_dir)
        for lbl in KONTAM_CLASSES_DEFAULT:
            lbl_dir = taco_dir / lbl
            if not lbl_dir.is_dir():
                print(f"[WARN] Folder TACO tidak ditemukan (dilewati): {lbl_dir}", file=sys.stderr)
                continue
            for img_path in sorted(p for p in lbl_dir.iterdir() if p.suffix.lower() in IMG_EXTS):
                j_pred, _, j_conf = infer(img_path, jenis_model, jenis_classes)
                k_pred, k_scores, k_conf = infer(img_path, kontam_model, kontam_classes)
                k_status = status_with_threshold(k_pred, k_conf, args.threshold)
                rek, alasan = recommend(j_pred, k_pred, k_conf, args.threshold, jenis_conf=j_conf)
                rows.append({
                    "sumber": "taco_terlabel_manual",
                    "kelas_asli": "",
                    "label_kontam_manual": lbl,
                    "file": f"{lbl}/{img_path.name}",
                    "jenis_pred": normalize_jenis(j_pred),
                    "jenis_keyakinan": round(j_conf, 4),
                    "kontam_pred_argmax": k_pred,
                    "kontam_p_bersih": round(k_scores.get("bersih", 0.0), 4),
                    "kontam_p_terkontaminasi": round(k_scores.get("terkontaminasi", 0.0), 4),
                    "kontam_keyakinan": round(k_conf, 4),
                    "kontam_status_ambang": k_status,
                    "rekomendasi": rek,
                    "alasan": alasan,
                })

    if not rows:
        print("[ERROR] Tidak ada gambar yang ditemukan untuk dievaluasi.", file=sys.stderr)
        return 2

    summary = summarize_rows(rows, args.threshold)
    csv_p, json_p, txt_p, report_txt = write_outputs(rows, summary, Path(args.out_dir))
    print(report_txt)
    print(f"Tersimpan: {csv_p}\nTersimpan: {json_p}\nTersimpan: {txt_p}")
    return 0


def run_selftest() -> int:
    """Uji unit murni (tanpa model nyata / tanpa tebakan palsu di luar uji unit)."""
    assert recommend("PET", "bersih", 0.85, 0.70, 0.90)[0] == "PET_BERSIH"
    assert recommend("PET", "bersih", 0.65, 0.70, 0.90)[0] == "PERIKSA_MANUAL"
    assert recommend("PET", "bersih", 0.85, 0.70, 0.60)[0] == "PERIKSA_MANUAL"
    assert recommend("PET", "terkontaminasi", 0.80, 0.70, 0.90)[0] == "CUCI_DULU"
    assert recommend("HDPE", "bersih", 0.80, 0.70, 0.90)[0] == "RESIDU"
    assert recommend("non-plastik", "bersih", 0.90, 0.70, 0.90)[0] == "RESIDU"

    sample_rows = [
        {"sumber": "uji_eksternal_100", "kelas_asli": "PET", "label_kontam_manual": "", "file": "a.jpg",
         "jenis_pred": "PET", "jenis_keyakinan": 0.91, "kontam_pred_argmax": "bersih",
         "kontam_p_bersih": 0.82, "kontam_p_terkontaminasi": 0.18, "kontam_keyakinan": 0.82,
         "kontam_status_ambang": "BERSIH", "rekomendasi": "PET_BERSIH", "alasan": "ok"},
        {"sumber": "uji_eksternal_100", "kelas_asli": "HDPE", "label_kontam_manual": "", "file": "b.jpg",
         "jenis_pred": "non_plastik", "jenis_keyakinan": 0.80, "kontam_pred_argmax": "terkontaminasi",
         "kontam_p_bersih": 0.40, "kontam_p_terkontaminasi": 0.60, "kontam_keyakinan": 0.60,
         "kontam_status_ambang": "PERIKSA_MANUAL", "rekomendasi": "PERIKSA_MANUAL", "alasan": "low"},
        {"sumber": "taco_terlabel_manual", "kelas_asli": "", "label_kontam_manual": "bersih", "file": "bersih/1.jpg",
         "jenis_pred": "PET", "jenis_keyakinan": 0.80, "kontam_pred_argmax": "bersih",
         "kontam_p_bersih": 0.75, "kontam_p_terkontaminasi": 0.25, "kontam_keyakinan": 0.75,
         "kontam_status_ambang": "BERSIH", "rekomendasi": "PET_BERSIH", "alasan": "ok"},
        {"sumber": "taco_terlabel_manual", "kelas_asli": "", "label_kontam_manual": "terkontaminasi", "file": "terkontaminasi/1.jpg",
         "jenis_pred": "PET", "jenis_keyakinan": 0.80, "kontam_pred_argmax": "bersih",
         "kontam_p_bersih": 0.65, "kontam_p_terkontaminasi": 0.35, "kontam_keyakinan": 0.65,
         "kontam_status_ambang": "PERIKSA_MANUAL", "rekomendasi": "PERIKSA_MANUAL", "alasan": "low"},
    ]
    summary = summarize_rows(sample_rows, 0.70)
    assert summary["model_jenis_argmax"]["accuracy"] == 0.5
    assert summary["taco_kontaminasi_manual"]["argmax"]["per_class"]["terkontaminasi"]["recall"] == 0.0
    assert summary["taco_kontaminasi_manual"]["argmax"]["confusion_matrix"]["bersih"]["bersih"] == 1
    with tempfile.TemporaryDirectory() as td:
        csv_p, json_p, txt_p, _ = write_outputs(sample_rows, summary, Path(td))
        assert csv_p.exists() and json_p.exists() and txt_p.exists()
    print("SELFTEST OK: rekomendasi, metrik multiclass, TACO terpisah, dan ekspor CSV/JSON/TXT lolos.")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Evaluasi gabungan dua model EcoSort AI (aman weights_only=True)")
    ap.add_argument("--data-dir", default="./uji-eksternal", help="Folder berisi PET/, HDPE/, PP/, non_plastik/")
    ap.add_argument("--taco-dir", default="", help="Opsional: folder TACO berisi bersih/ dan terkontaminasi/")
    ap.add_argument("--jenis-model", default="./best_jenis.pt", help="Path bobot model jenis Zidan")
    ap.add_argument("--jenis-classes", default=",".join(JENIS_CLASSES_DEFAULT), help="Urutan label model jenis")
    ap.add_argument("--kontaminasi-model", default="./best_kontaminasi_full.pt", help="Path bobot model kontaminasi Orang 2")
    ap.add_argument("--threshold", type=float, default=0.70, help="Ambang PERIKSA_MANUAL (default 0.70)")
    ap.add_argument("--out-dir", default="./hasil-eval-gabungan", help="Folder keluaran CSV/JSON/TXT")
    ap.add_argument("--selftest", action="store_true", help="Jalankan uji logika murni tanpa bobot .pt")
    args = ap.parse_args()
    if args.selftest:
        return run_selftest()
    return run_eval(args)


if __name__ == "__main__":
    raise SystemExit(main())
