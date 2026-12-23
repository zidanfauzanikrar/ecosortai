#!/usr/bin/env python3
"""Full fine-tuning MobileNetV3-Large untuk klasifikasi kontaminasi EcoSort (Orang 2).
Ditulis baru 2026-12-23. Semua layer dilatih (bukan frozen backbone).
Effective batch 32 via gradient accumulation micro-batch 8x4 demi memori CPU cell.
"""
import os, time, json, random
os.environ.setdefault("TORCH_HOME", os.path.expanduser("~/workspace/ecosort-role2/torch_cache"))
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms, models
from sklearn.metrics import classification_report, confusion_matrix, f1_score, accuracy_score
import csv

SEED = 42
random.seed(SEED); np.random.seed(SEED); torch.manual_seed(SEED)
torch.set_num_threads(4)
BASE = os.path.expanduser("~/workspace/ecosort-role2")
CACHE = os.path.join(BASE, "cache224")
CLASSES = ["bersih", "terkontaminasi"]  # ImageFolder alphabetical: bersih=0, terkontaminasi=1
EPOCHS, LR, MICRO, ACCUM = 8, 3e-4, 8, 4
MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]

train_tf = transforms.Compose([
    transforms.RandomHorizontalFlip(),
    transforms.RandomRotation(10),
    transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.15),
    transforms.ToTensor(), transforms.Normalize(MEAN, STD)])
eval_tf = transforms.Compose([transforms.ToTensor(), transforms.Normalize(MEAN, STD)])

def loader(split, tf, shuffle=False):
    ds = datasets.ImageFolder(os.path.join(CACHE, split), transform=tf)
    assert ds.classes == CLASSES, ds.classes
    return ds, DataLoader(ds, batch_size=MICRO, shuffle=shuffle, num_workers=0)

train_ds, train_dl = loader("train", train_tf, shuffle=True)
val_ds, val_dl = loader("val", eval_tf)
test_ds, test_dl = loader("test", eval_tf)
counts = np.bincount(train_ds.targets, minlength=2).astype(float)
weights = torch.tensor(counts.sum() / (2 * counts), dtype=torch.float32)
print(f"train={len(train_ds)} counts={counts.tolist()} weights={weights.tolist()}", flush=True)
print(f"val={len(val_ds)} test={len(test_ds)}", flush=True)

model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.IMAGENET1K_V1)
in_f = model.classifier[3].in_features
model.classifier[3] = nn.Linear(in_f, 2)
for p in model.parameters():
    p.requires_grad = True
opt = torch.optim.AdamW(model.parameters(), lr=LR, weight_decay=1e-4)
sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS)
crit = nn.CrossEntropyLoss(weight=weights)

@torch.no_grad()
def predict(dl):
    model.eval(); ys, ps, probs = [], [], []
    for x, y in dl:
        p = torch.softmax(model(x), 1).numpy()
        probs.append(p); ys += y.tolist(); ps += p.argmax(1).tolist()
    return np.array(ys), np.array(ps), np.vstack(probs)

history, best_f1, best_state, best_epoch = [], -1, None, -1
start_epoch = 1
CKPT = os.path.join(BASE, "full_finetune_ckpt.pt")
if os.path.exists(CKPT):
    ck = torch.load(CKPT, weights_only=False)
    model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
    history, best_f1, best_state, best_epoch = ck["history"], ck["best_f1"], ck["best_state"], ck["best_epoch"]
    start_epoch = ck["epoch"] + 1
    print(f"RESUME dari checkpoint epoch {ck['epoch']}, lanjut epoch {start_epoch}", flush=True)
base_elapsed = history[-1]["elapsed_s"] if history else 0.0
t0 = time.time() - base_elapsed
for epoch in range(start_epoch, EPOCHS + 1):
    model.train(); run_loss, n_seen, step = 0.0, 0, 0
    opt.zero_grad()
    for x, y in train_dl:
        loss = crit(model(x), y) / ACCUM
        loss.backward()
        run_loss += loss.item() * ACCUM * len(y); n_seen += len(y); step += 1
        if step % ACCUM == 0 or step == len(train_dl):
            opt.step(); opt.zero_grad()
    sched.step()
    vy, vp, _ = predict(val_dl)
    vf1 = f1_score(vy, vp, average="macro"); vacc = accuracy_score(vy, vp)
    rec_kotor = ((vp == 1) & (vy == 1)).sum() / max((vy == 1).sum(), 1)
    el = time.time() - t0
    row = dict(epoch=epoch, train_loss=run_loss / n_seen, val_macro_f1=float(vf1),
               val_acc=float(vacc), val_recall_kotor=float(rec_kotor), elapsed_s=el)
    history.append(row)
    print(f"epoch {epoch}/{EPOCHS} loss={row['train_loss']:.4f} val_macroF1={vf1:.4f} "
          f"val_acc={vacc:.4f} val_recall_kotor={rec_kotor:.4f} elapsed={el/60:.1f}min", flush=True)
    if vf1 > best_f1:
        best_f1, best_epoch = vf1, epoch
        best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        torch.save({"state_dict": best_state, "classes": CLASSES, "best_epoch": epoch,
                    "val_macro_f1": float(vf1), "arch": "mobilenet_v3_large"},
                   os.path.join(BASE, "best_kontaminasi_full.pt"))
        print(f"  -> best baru, disimpan (epoch {epoch})", flush=True)
    torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                "history": history, "best_f1": best_f1, "best_state": best_state,
                "best_epoch": best_epoch, "epoch": epoch}, CKPT)

model.load_state_dict(best_state)
vy, vp, vprob = predict(val_dl)
ty, tp, tprob = predict(test_dl)
test_f1 = f1_score(ty, tp, average="macro"); test_acc = accuracy_score(ty, tp)
cm = confusion_matrix(ty, tp).tolist()
report = classification_report(ty, tp, target_names=CLASSES, digits=4)

# Akurasi per tutup botol dari dataset.csv (Top/Cap) + nama file test = ID.jpg
cap = {}
with open(os.path.join(BASE, "dataset.csv"), newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        cap[str(r["ID"])] = r.get("Top/Cap", "")
cap_rows = {}
for (path, label), pred in zip(test_ds.samples, tp):
    fid = os.path.splitext(os.path.basename(path))[0]
    key = {"Yes": "bertutup", "No": "tanpa_tutup"}.get(cap.get(fid, ""), "tidak_diketahui")
    a = cap_rows.setdefault(key, [0, 0]); a[1] += 1; a[0] += int(pred == label)
cap_txt = {k: dict(benar=v[0], n=v[1], akurasi=v[0] / v[1]) for k, v in sorted(cap_rows.items())}

# Threshold sweep PERIKSA_MANUAL dari val: lolos bila max prob >= t
sweep = []
for t in [0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9]:
    conf = vprob.max(1); keep = conf >= t
    sweep.append(dict(threshold=t, lolos=int(keep.sum()), manual_pct=float(1 - keep.mean()),
                      akurasi_lolos=float((vp[keep] == vy[keep]).mean()) if keep.any() else None))

result = dict(best_epoch=best_epoch, best_val_macro_f1=float(best_f1), history=history,
              test_macro_f1=float(test_f1), test_acc=float(test_acc), confusion_matrix=cm,
              per_tutup=cap_txt, threshold_sweep_val=sweep,
              total_time_s=time.time() - t0)
with open(os.path.join(BASE, "full_finetune_result.json"), "w") as f:
    json.dump(result, f, indent=2)

lines = []
lines.append("HASIL FULL FINE-TUNING KONTAMINASI ECOSORT (ORANG 2)")
lines.append("=" * 60)
lines.append("")
lines.append("METODE PERSIS")
lines.append("- Arsitektur: MobileNetV3-Large pretrained ImageNet (IMAGENET1K_V1), kepala diganti Linear 2 kelas.")
lines.append("- FULL fine-tuning: semua layer dilatih (requires_grad=True untuk seluruh parameter), bukan frozen backbone.")
lines.append("- Input 224x224 dari cache224 (train 2583: 1912 bersih/671 terkontaminasi; val 357; test 360).")
lines.append("- Optimizer AdamW lr 3e-4, weight decay 1e-4, cosine annealing 8 epoch.")
lines.append("- Effective batch 32 (micro-batch 8 x gradient accumulation 4, demi memori CPU cell).")
lines.append(f"- Weighted cross-entropy, bobot kelas bersih={weights[0]:.4f}, terkontaminasi={weights[1]:.4f}.")
lines.append("- Augmentasi train: horizontal flip, rotasi acak maks 10 derajat, color jitter ringan. Val/test tanpa augmentasi.")
lines.append("- Normalisasi ImageNet mean/std. Seed 42. CPU 4 thread.")
lines.append("- Best model dipilih dari val macro-F1 tertinggi; test dievaluasi sekali dengan model terbaik itu.")
lines.append("")
lines.append("ANGKA PER EPOCH")
for h in history:
    lines.append(f"epoch {h['epoch']}: train_loss={h['train_loss']:.4f} val_macroF1={h['val_macro_f1']:.4f} "
                 f"val_acc={h['val_acc']:.4f} val_recall_kotor={h['val_recall_kotor']:.4f} "
                 f"elapsed={h['elapsed_s']/60:.1f} menit")
lines.append("")
lines.append(f"MODEL TERBAIK: epoch {best_epoch}, val macro-F1 {best_f1:.4f}")
lines.append(f"TEST (sekali, model terbaik): macro-F1 {test_f1:.4f}, akurasi {test_acc:.4f} "
             f"({int((tp==ty).sum())}/{len(ty)})")
lines.append(f"Confusion matrix test [[bersih_benar, bersih_salah], [kotor_salah, kotor_benar]]: {cm}")
lines.append("")
lines.append("CLASSIFICATION REPORT TEST")
lines.append(report)
lines.append("AKURASI TEST PER TUTUP BOTOL (metadata Top/Cap dataset.csv)")
for k, v in cap_txt.items():
    lines.append(f"- {k}: {v['akurasi']:.4f} ({v['benar']}/{v['n']})")
lines.append("")
lines.append("THRESHOLD SWEEP PERIKSA_MANUAL (dari val, lolos bila keyakinan maks >= threshold)")
for s in sweep:
    lines.append(f"- t={s['threshold']:.2f}: lolos {s['lolos']}/{len(vy)}, manual {s['manual_pct']*100:.1f}%, "
                 f"akurasi yang lolos {s['akurasi_lolos']:.4f}")
lines.append("")
lines.append("PERBANDINGAN VS FROZEN-BACKBONE SEBELUMNYA")
lines.append("- Frozen-backbone: val macro-F1 0,705; test macro-F1 0,646; test akurasi 0,706; recall kotor 0,609.")
lines.append(f"- Full fine-tuning: val macro-F1 {best_f1:.4f}; test macro-F1 {test_f1:.4f}; test akurasi {test_acc:.4f}; "
             f"recall kotor {cm[1][1]/max(cm[1][0]+cm[1][1],1):.4f}.")
lines.append("")
lines.append("KETERBATASAN")
lines.append("- Data satu sumber (MMoRWaD), foto kondisi terkontrol; belum uji foto sendiri di lapangan/kantin.")
lines.append("- Kelas tidak seimbang (kotor 26% train), ditangani weighted loss, precision kotor tetap perlu dibaca apa adanya.")
lines.append("- Confound tutup botol: item bertutup lebih sering terkontaminasi di data; akurasi per tutup dilaporkan terpisah.")
lines.append("- Deteksi hanya kontaminasi visual dari foto; bau, isi botol tertutup, kontaminasi kimia tidak terdeteksi.")
lines.append("- Lisensi record dataset Zenodo tidak tercantum (yang CC BY artikel jurnalnya); jangan klaim dataset CC BY, jangan unggah ulang foto ke repo publik.")
lines.append("- Training CPU effective batch 32 via akumulasi gradien; statistik batch-norm dari micro-batch 8.")
lines.append(f"- Total waktu training+evaluasi: {(time.time()-t0)/60:.1f} menit.")
lines.append("")
lines.append("Model: best_kontaminasi_full.pt (state_dict + classes + best_epoch + val_macro_f1).")
with open(os.path.join(BASE, "HASIL-FULL-FINETUNING.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines), flush=True)
print("SELESAI", flush=True)
