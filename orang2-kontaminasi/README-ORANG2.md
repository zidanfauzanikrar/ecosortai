# EcoSort AI — Bagian Orang 2 (Kontaminasi Visual + Dashboard + Uji Eksternal)

*Pembaruan sinkronisasi 24 Desember 2026 — siap menggantikan `orang2-kontaminasi/README-ORANG2.md` bila kamu memerintahkan push ke repo.*

Bagian Muhammad Arsyad Arroyan (Universitas Negeri Jakarta, Bisnis Digital): model deteksi kontaminasi visual bersih lawan terkontaminasi, *dashboard Waste Audit*, uji eksternal internet, dan draf proposal awal. Model jenis plastik (`PET`/`HDPE`/`PP`/`non_plastik`) adalah bagian Orang 1 (Zidan).

## Catatan penting pembacaan repo

- **`role2_training_kontaminasi.ipynb`** adalah *template* Colab GPU yang **belum dieksekusi** (0 output sel). Angka resmi berasal dari skrip CPU yang benar-benar dijalankan: `train_full_finetune.py` (`HASIL-FULL-FINETUNING.txt`, `full_finetune_result.json`), jalur cadangan *frozen-backbone* (`HASIL-FROZEN-BACKBONE.txt`), dan `prediksi_100_sampel.py` (`uji-eksternal/HASIL-PREDIKSI-100-SAMPEL.txt`).
- **Uji kontaminasi eksternal resmi saat ini adalah 80 *crop* TACO (40/40)** di `uji-eksternal/HASIL-PREDIKSI-100-SAMPEL.txt` dan `prediksi_100_sampel_dan_taco80.csv`. File `uji-kontaminasi-eksternal/HASIL-UJI-KONTAMINASI-EKSTERNAL.txt` dan `hasil_prediksi.csv` masih menyimpan versi lama 44 *crop* (22/22) dan tidak boleh dicampur dengan angka 80 *crop*.
- **Bobot model `.pt` (17 MB) dan foto MMoRWaD tidak ikut di-push ke GitHub.** Di repo publik per commit `f695b63`, baru 15 dari 25 foto `uji-eksternal/PET/` yang terunggah. Skrip training/prediksi lokal mengarah ke `~/workspace/ecosort-role2/`.

## Ringkasan angka terverifikasi (Orang 2)

Data latih/uji internal: MMoRWaD, 3.300 sampel (721 item fisik, *split* resmi per item, nol kebocoran): *train* 2.583 (1.912 bersih / 671 terkontaminasi), *val* 357 (272 / 85), *test* 360 (273 / 87). Jebakan tutup botol: bertutup 42,7% terkontaminasi vs tanpa tutup 13,2%.

| Versi model | *Val macro-F1* | *Test macro-F1* | *Test* akurasi | *Recall* kotor | *Precision* kotor | Akurasi bertutup / tanpa tutup |
|---|---:|---:|---:|---:|---:|---:|
| Versi A: *Frozen-backbone* + LR (bukan *full fine-tuning*) | 0,705 | 0,646 | 0,706 (254/360) | 0,609 (53/87) | 0,424 | 0,655 / 0,751 |
| Versi B: *Full fine-tuning* (8 *epoch*, CPU) | 0,6756 | 0,6520 | 0,7333 (264/360) | 0,5172 (45/87) | 0,4545 | 0,6784 / 0,7831 |

Uji eksternal internet (sumber berbeda dari MMoRWaD, Drinking Waste, TrashNet, PlasticWaste-DB):
- **100 sampel lintas kelas** (25 PET RECLAIM, 25 HDPE RECLAIM, 25 PP ScanYourTrash, 25 non-plastik TACO — tanpa label kontaminasi resmi, dilaporkan distribusi ambang 0,70, **bukan akurasi**): *Full* = 29 bersih / 17 kotor / 54 `PERIKSA_MANUAL`; *Frozen* = 7 / 73 / 20; kesepakatan dua model hanya 46/100.
- **80 *crop* TACO berlabel manual** (40 bersih / 40 terkontaminasi, 77 foto unik, subset botol seimbang tutup 7/4 vs 7/4): *Full* akurasi 0,537 (43/80), *recall* kotor 0,375 (40/80 masuk `PERIKSA_MANUAL`); *Frozen* akurasi 0,562 (45/80), *recall* kotor 0,975 **tetapi bersih benar hanya 6/40** (jangan kutip 0,975 tanpa konteks ini).

Kesimpulan domain: internal 73,3% turun menjadi 53,7%–56,2% pada foto luar ruang internet. Performa di kantin Indonesia belum terbukti. Uji penentu adalah foto sendiri 40/40 seimbang tutup (`uji-kontaminasi-eksternal/PROTOKOL-FOTO-SENDIRI-40-40.txt`).

## Catatan dataset & lisensi

- **MMoRWaD:** Kalaitzis dkk. (2026), *Data* 11(9), 234, DOI `10.3390/data11090234`. Foto tidak diunggah ulang ke repo publik. Catatan verifikasi API Zenodo (24 Des 2026): `22100809` adalah v1 dan `22226868` adalah v2 dari *concept DOI* `10.5281/zenodo.18364274`. Pastikan tim menyamakan catatan lisensi sebelum klaim publik.
- **KNR – PET –7:** terverifikasi 24 Des 2026 di Mendeley Data (Le Thanh, DOI `10.17632/5x9bzrk9ch.2`, `CC BY 4.0`, 5.000+ botol PET Vietnam, RAR ~3,27 GB). Kelasnya 7 kategori industri PET (`B1–B6`), bukan biner bersih lawan kotor sisa makanan, jadi belum diuji.
- **WaDaBa:** 4.000 foto berlabel resin, deformasi, tingkat kotor 0–3, tutup; butuh formulir persetujuan & kata sandi (belum dipakai).
- **SortWaste & CLICK:** tidak diunduh karena lisensi sumber resmi tidak jelas atau bertentangan.
- **Uji eksternal terverifikasi CC BY 4.0:** RECLAIM PET (`10.5281/zenodo.11065269`), RECLAIM HDPE (`10.5281/zenodo.11065210`), ScanYourTrash (`10.5281/zenodo.18768641`), arsip TACO (`10.5281/zenodo.3587843`; anotasi MIT; cek lisensi per foto sebelum redistribusi).
