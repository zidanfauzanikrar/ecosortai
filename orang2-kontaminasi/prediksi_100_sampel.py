import csv, os, math
from collections import Counter, defaultdict
import numpy as np, torch
from PIL import Image
from torchvision import models, transforms

BASE = os.path.expanduser("~/workspace/ecosort-role2")
tf = transforms.Compose([transforms.Resize((224,224)), transforms.ToTensor(),
    transforms.Normalize([0.485,0.456,0.406],[0.229,0.224,0.225])])

# Full fine-tuning model
full = models.mobilenet_v3_large(weights=None)
full.classifier[3] = torch.nn.Linear(full.classifier[3].in_features, 2)
ckpt = torch.load(f"{BASE}/best_kontaminasi_full.pt", map_location="cpu", weights_only=False)
full.load_state_dict(ckpt["state_dict"]); full.eval()

# Frozen backbone + logistic head
frozen_bb = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.IMAGENET1K_V1)
frozen_bb.eval()
head = torch.load(os.path.expanduser("~/workspace/proactivity/siang-23des-ecosort-training-cpu/best_kontaminasi.pt"),
                  map_location="cpu", weights_only=False)
coef = np.asarray(head["coef"]).ravel(); intercept = float(np.asarray(head["intercept"]).ravel()[0])
ambang_frozen = float(head["ambang_keputusan_terkontaminasi"])  # 0.51 for kotor decision

def predict(path):
    x = tf(Image.open(path).convert("RGB")).unsqueeze(0)
    with torch.no_grad():
        p_full = torch.softmax(full(x), 1)[0].numpy()
        feat = frozen_bb.avgpool(frozen_bb.features(x)).flatten().numpy()
    z = float(feat @ coef + intercept)
    p_kotor_frozen = 1/(1+math.exp(-z))
    return p_full, np.array([1-p_kotor_frozen, p_kotor_frozen])

def status(p, ambang=0.70):
    i = int(np.argmax(p))
    if p[i] < ambang: return "PERIKSA_MANUAL"
    return "BERSIH" if i == 0 else "TERKONTAMINASI"

rows = []
# 100 external samples, no official contamination label
for kelas in ["PET","HDPE","PP","non_plastik"]:
    d = f"{BASE}/uji-eksternal/{kelas}"
    for fn in sorted(os.listdir(d)):
        pf, pz = predict(os.path.join(d, fn))
        rows.append(dict(sumber="uji_eksternal_100", kelas=kelas, file=fn, label_manual="",
            full_p_bersih=round(float(pf[0]),4), full_p_terkontaminasi=round(float(pf[1]),4),
            full_status=status(pf), frozen_p_bersih=round(float(pz[0]),4),
            frozen_p_terkontaminasi=round(float(pz[1]),4), frozen_status=status(pz)))
# 80 TACO crops (40/40) with manual labels
for label in ["bersih","terkontaminasi"]:
    d = f"{BASE}/uji-kontaminasi-eksternal/{label}"
    for fn in sorted(os.listdir(d)):
        pf, pz = predict(os.path.join(d, fn))
        rows.append(dict(sumber="taco_80_terlabel_manual", kelas="taco", file=f"{label}/{fn}",
            label_manual=label,
            full_p_bersih=round(float(pf[0]),4), full_p_terkontaminasi=round(float(pf[1]),4),
            full_status=status(pf), frozen_p_bersih=round(float(pz[0]),4),
            frozen_p_terkontaminasi=round(float(pz[1]),4), frozen_status=status(pz)))

out_csv = f"{BASE}/uji-eksternal/prediksi_100_sampel_dan_taco80.csv"
with open(out_csv, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

lines = []
lines.append("HASIL PREDIKSI MODEL KONTAMINASI KE 100 SAMPEL UJI EKSTERNAL + 80 CROP TACO (40/40)")
lines.append("EcoSort AI Orang 2, 24 Desember 2026")
lines.append("")
lines.append("LABEL JUJUR")
lines.append("- Ini uji eksternal internet (RECLAIM, ScanYourTrash, TACO), BUKAN foto sendiri.")
lines.append("- 100 sampel uji eksternal tidak punya label kontaminasi resmi, jadi yang")
lines.append("  dilaporkan distribusi prediksi dan skor keyakinan, BUKAN akurasi.")
lines.append("- Akurasi hanya dari 80 crop TACO terlabel manual satu penilai.")
lines.append("- Ambang PERIKSA_MANUAL 0,70: keyakinan maks di bawah 0,70 masuk manual.")
lines.append("- Dua model: full fine-tuning (test internal acc 0,7333) dan frozen-backbone")
lines.append("  logistic regression (test internal acc 0,706, ambang keputusan kotor 0,51;")
lines.append("  di tabel ini status frozen tetap memakai ambang manual 0,70 agar sebanding).")
lines.append("")
for model in ["full","frozen"]:
    lines.append(f"DISTRIBUSI PREDIKSI 100 SAMPEL, MODEL {model.upper()}")
    for kelas in ["PET","HDPE","PP","non_plastik"]:
        c = Counter(r[f"{model}_status"] for r in rows if r["sumber"]=="uji_eksternal_100" and r["kelas"]==kelas)
        conf = [max(r[f"{model}_p_bersih"], r[f"{model}_p_terkontaminasi"]) for r in rows
                if r["sumber"]=="uji_eksternal_100" and r["kelas"]==kelas]
        lines.append(f"- {kelas}: BERSIH {c['BERSIH']}, TERKONTAMINASI {c['TERKONTAMINASI']}, "
                     f"PERIKSA_MANUAL {c['PERIKSA_MANUAL']} dari 25; keyakinan rata-rata {np.mean(conf):.3f}")
    c = Counter(r[f"{model}_status"] for r in rows if r["sumber"]=="uji_eksternal_100")
    lines.append(f"- TOTAL: BERSIH {c['BERSIH']}, TERKONTAMINASI {c['TERKONTAMINASI']}, PERIKSA_MANUAL {c['PERIKSA_MANUAL']} dari 100")
    lines.append("")
    taco = [r for r in rows if r["sumber"]=="taco_80_terlabel_manual"]
    for ambang_label, pred in [("tanpa ambang manual (argmax)", lambda r: "bersih" if r[f"{model}_p_bersih"]>=r[f"{model}_p_terkontaminasi"] else "terkontaminasi")]:
        benar = sum(1 for r in taco if pred(r)==r["label_manual"])
        kotor = [r for r in taco if r["label_manual"]=="terkontaminasi"]
        recall = sum(1 for r in kotor if pred(r)=="terkontaminasi")/len(kotor)
        lines.append(f"AKURASI 80 CROP TACO (40/40), MODEL {model.upper()}, {ambang_label}: {benar}/80 = {benar/80:.3f}; recall kotor {recall:.3f}")
        bb=sum(1 for r in taco if r["label_manual"]=="bersih" and pred(r)=="bersih")
        bk=40-bb; kb=sum(1 for r in taco if r["label_manual"]=="terkontaminasi" and pred(r)=="bersih"); kk=40-kb
        lines.append(f"- Confusion matrix [[bersih_benar, bersih_salah],[kotor_salah, kotor_benar]]: [[{bb}, {bk}], [{kb}, {kk}]]")
    c = Counter(r[f"{model}_status"] for r in taco)
    lines.append(f"- Distribusi status ambang 0,70 di 80 crop: BERSIH {c['BERSIH']}, TERKONTAMINASI {c['TERKONTAMINASI']}, PERIKSA_MANUAL {c['PERIKSA_MANUAL']}")
    lines.append("")
agree = sum(1 for r in rows if r["sumber"]=="uji_eksternal_100" and
            (r["full_p_bersih"]>=0.5)==(r["frozen_p_bersih"]>=0.5))
lines.append(f"KESEPAKATAN DUA MODEL (argmax) DI 100 SAMPEL: {agree}/100")
lines.append("")
lines.append("CATATAN DOMAIN")
lines.append("- Foto RECLAIM conveyor, ScanYourTrash, dan TACO beda domain dari foto")
lines.append("  terkontrol MMoRWaD tempat model dilatih. Distribusi PERIKSA_MANUAL yang")
lines.append("  tinggi adalah sinyal beda domain itu, bukan vonis kualitas model.")
lines.append("- Uji penentu tetap foto sendiri 40 bersih 40 kotor seimbang tutup,")
lines.append("  protokolnya sudah siap. Sampai itu ada, klaim akurasi lapangan jangan dibuat.")
open(f"{BASE}/uji-eksternal/HASIL-PREDIKSI-100-SAMPEL.txt","w").write("\n".join(lines)+"\n")
print("\n".join(lines))
