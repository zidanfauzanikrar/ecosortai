# EcoSort AI — Waste Audit Dashboard

Dashboard web untuk lomba Sustainable Industry Hack 2026, bagian Orang 2
(deteksi kontaminasi + dashboard audit).

## Cara jalan (persis)

Dari folder ini, pakai venv PyTorch CPU yang sudah ada di folder induk:

```sh
cd ~/workspace/ecosort-role2/dashboard
../venv/bin/python app.py
```

Lalu buka **http://127.0.0.1:8765** di browser. Berhenti: `Ctrl+C`.
Port lain: `../venv/bin/python app.py --port 9000`.
Tidak perlu install apa pun: stack-nya stdlib `http.server` + PyTorch + Pillow
dari `../venv` (Flask/FastAPI tidak ada di venv, jadi tidak dipakai).

Cek logika rekomendasi tanpa server:

```sh
../venv/bin/python app.py --selftest
```

## Nyata vs stub — baca ini sebelum demo

| Bagian | Status |
|---|---|
| Model kontaminasi (`bersih` / `terkontaminasi`) | **NYATA.** MobileNetV3-Large full fine-tuning, bobot `../best_kontaminasi_full.pt` dimuat backend (`weights_only=True`) dan dijalankan tiap upload. Test acc 0,7333 (264/360), macro-F1 0,652. Detail: `../HASIL-FULL-FINETUNING.txt`. |
| Model jenis plastik (PET/HDPE/PP/non-plastik) | **STUB / INPUT MANUAL.** Itu model Zidan (test acc dilaporkan 0,839), bobotnya **tidak tersedia lokal**, jadi TIDAK dijalankan di sini. Dropdown jenis di UI terlabel "STUB / INPUT MANUAL" dan respons API membawa `jenis_nyata: false`. Jangan klaim jenis adalah prediksi model sebelum bobot Zidan terpasang. |

## Cara kerja

1. Upload foto → backend menjalankan model kontaminasi nyata (resize 224×224,
   normalisasi ImageNet, sama seperti training).
2. Jenis diambil dari dropdown stub/manual.
3. Rekomendasi gabungan (audit jalur PET):
   - keyakinan kontaminasi < ambang → `PERIKSA_MANUAL`
   - `non-plastik` → `RESIDU`
   - plastik `terkontaminasi` → `CUCI_DULU`
   - `PET` + `bersih` → `PET_BERSIH`
   - HDPE/PP bersih → `RESIDU` (keluar dari jalur PET; pisahkan manual)
4. Ambang keyakinan bisa digeser di UI (default 0,70 — dari threshold sweep
   validasi: 16,2% masuk manual, akurasi yang lolos 0,796).
5. Setiap analisis tercatat ke tabel audit dan `data/audit.csv`.

## Endpoint

| Method | Path | Fungsi |
|---|---|---|
| GET | `/` | halaman dashboard |
| GET | `/api/health` | status model nyata vs stub |
| POST | `/api/predict` | multipart: `file` (foto), `jenis_stub`, `ambang` → JSON hasil + tercatat ke audit |
| GET | `/api/audit` | semua baris audit (JSON) |
| GET | `/api/export.csv` | unduh audit sebagai CSV |

Contoh uji dari terminal (server harus jalan):

```sh
curl -s -F file=@../uji-eksternal/PET/PET_01_frame0.jpg -F jenis_stub=PET -F ambang=0.70 \
  http://127.0.0.1:8765/api/predict
curl -s http://127.0.0.1:8765/api/export.csv
```

## Data audit

`data/audit.csv` (kolom: waktu, nama_file, jenis_plastik, jenis_sumber,
kontaminasi, skor_bersih, skor_terkontaminasi, keyakinan, ambang, rekomendasi,
alasan). Reset audit: hapus file itu saat server mati. Lokasi bisa diganti
lewat env `ECOSORT_AUDIT_CSV`; path model lewat `ECOSORT_MODEL`.

## Keterbatasan

- Deteksi hanya kontaminasi **visual** dari foto; bau, isi botol tertutup, dan
  kontaminasi kimia tidak terdeteksi.
- Model kontaminasi dilatih dari satu sumber (MMoRWaD, foto terkontrol);
  akurasi di foto lapangan/kantin belum teruji.
- Selama jenis masih stub, rekomendasi hanya sebaik input manual jenisnya.
  Langkah berikutnya: pasang bobot model Zidan di `predict` jenis, ganti label
  stub, lalu uji gabungan dua model pada `../uji-eksternal/`.
