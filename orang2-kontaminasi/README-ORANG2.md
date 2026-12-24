# EcoSort AI — Bagian Orang 2 (Kontaminasi Visual, Dashboard & Uji Eksternal)

Bagian Muhammad Arsyad Arroyan (Universitas Negeri Jakarta, Bisnis Digital) untuk **Sustainable Industry Hack 2026** (STP UPN "Veteran" Jawa Timur, Track 2: *Smart Waste Factory*). Cakupan: model deteksi kontaminasi visual (`BERSIH` vs `TERKONTAMINASI`), *dashboard Waste Audit*, uji eksternal internet, draf proposal awal, dan paket riset Bulan 1. Model jenis plastik (`PET`/`HDPE`/`PP`/`non_plastik`) adalah bagian Orang 1 (Zidan Fauzan Ikrar) di `notebooks/role1_training.ipynb`.

## Peta berkas `orang2-kontaminasi/`

| Jalur | Peran | Status |
|---|---|---|
| `README-ORANG2.md` | Ringkasan angka, status data, lisensi, dan catatan kejujuran Orang 2 | Aktif |
| `train_full_finetune.py` | Skrip pelatihan CPU MobileNetV3-Large *full fine-tuning* (8 *epoch*) | Dijalankan |
| `role2_training_kontaminasi.ipynb` | *Template* Colab GPU (0 output sel) | Belum dieksekusi |
| `HASIL-FULL-FINETUNING.txt`, `full_finetune_result.json` | Hasil resmi Versi B (*full fine-tuning*, MMoRWaD) | Terverifikasi |
| `HASIL-FROZEN-BACKBONE.txt` | Hasil resmi Versi A (*frozen-backbone* + *logistic regression*) | Terverifikasi |
| `prediksi_100_sampel.py` | Skrip historis evaluasi 2 versi kontaminasi pada 100 sampel + 80 *crop* TACO | Dijalankan |
| `eval_gabungan_siap_pakai.py` | Skrip evaluasi gabungan Model 1 (Zidan) + Model 2 (Arsyad), `weights_only=True`, `--selftest` | Siap pakai |
| `dashboard/app.py`, `dashboard/README.md` | *Waste Audit Dashboard* satu halaman datar, hook `best_jenis.pt`, ekspor CSV | Siap pakai (`--selftest` OK) |
| `proposal/DRAF-PROPOSAL-ECOSORT-AI.{md,txt}` | Draf proposal lengkap (8.340 kata, 15 rujukan, `[PERLU DATA]` ditandai terang) | Siap salin ke GDocs |
| `proposal/TEMPLATE-RISET-BULAN-1.md` | Draf konfirmasi panitia, pesan Zidan, wawancara 3–5 pengguna, lembar timbang & pengepul | Siap isi |
| `uji-eksternal/` | Log 100 sampel lintas kelas, hasil resmi 100 sampel + **80 *crop* TACO (40/40)**, 15/25 foto `PET/` | Terverifikasi (foto parsial) |
| `uji-kontaminasi-eksternal/` | Log 80 *crop* TACO, protokol foto sendiri 40/40, bukti sumber, **arsip lama n=44** | Aktif + arsip berlabel |

## Catatan penting pembacaan repo

- **Sumber angka resmi:** `role2_training_kontaminasi.ipynb` belum dijalankan (0 output sel). Angka resmi berasal dari keluaran skrip CPU: `HASIL-FULL-FINETUNING.txt`, `full_finetune_result.json`, `HASIL-FROZEN-BACKBONE.txt`, dan `uji-eksternal/HASIL-PREDIKSI-100-SAMPEL.txt`.
- **Uji kontaminasi eksternal resmi = 80 *crop* TACO (40/40)** (`uji-eksternal/HASIL-PREDIKSI-100-SAMPEL.txt` dan `prediksi_100_sampel_dan_taco80.csv`). Berkas `uji-kontaminasi-eksternal/HASIL-UJI-KONTAMINASI-EKSTERNAL.txt` dan `hasil_prediksi.csv` diberi label **arsip lama n = 44 (22/22)** dan tidak boleh dicampur dengan angka 80 *crop*.
- **Berkas besar & foto latih tidak diunggah:** bobot `.pt` (17 MB) dan foto MMoRWaD tidak ikut di-push ke GitHub. Di folder `uji-eksternal/` baru 15 dari 25 foto `PET/` yang terunggah (`HDPE/`, `PP/`, `non_plastik/` tidak diunggah). Skrip training/prediksi lokal merujuk ke `~/workspace/ecosort-role2/`.
- **Aturan resmi lomba (`hackathonupnvjt.id`, diakses 24 Des 2026):** laman `/faq` menyatakan pendaftaran terbuka lintas institusi **tanpa kewajiban memiliki anggota dari UPN "Veteran" Jawa Timur** (tim 3–6 orang, gratis, TKT 3–4, PDF ≤ 5 MB, tutup **25 Desember 2026**, wajib *Surat Pernyataan*). Tetap cocokkan terhadap PDF Buku Panduan dan konfirmasi `hackathonupnvjt2026@gmail.com`. Rubrik resmi `/juknis`: Urgensi **20%**, Kebaruan **20%**, Potensi Adopsi **20%**, Tim **15%**, Dampak Lingkungan & Ekonomi **15%**, Kualitas Proposal **10%**.

## Ringkasan angka terverifikasi (Orang 2)

Data latih/uji internal: MMoRWaD, 3.300 sampel (721 item fisik, *split* resmi per item, nol kebocoran): *train* 2.583 (1.912 bersih / 671 terkontaminasi), *val* 357 (272 / 85), *test* 360 (273 / 87). Jebakan tutup botol: bertutup 42,7% terkontaminasi vs tanpa tutup 13,2%.

| Versi model | *Val macro-F1* | *Test macro-F1* | *Test* akurasi | *Recall* kotor | *Precision* kotor | Akurasi bertutup / tanpa tutup |
|---|---:|---:|---:|---:|---:|---:|
| Versi A: *Frozen-backbone* + LR (bukan *full fine-tuning*) | 0,705 | 0,646 | 0,706 (254/360) | 0,609 (53/87) | 0,424 | 0,655 / 0,751 |
| Versi B: *Full fine-tuning* (8 *epoch*, CPU) | 0,6756 | 0,6520 | 0,7333 (264/360) | 0,5172 (45/87) | 0,4545 | 0,6784 / 0,7831 |

Uji eksternal internet (sumber berbeda dari MMoRWaD, Drinking Waste, TrashNet, PlasticWaste-DB):
- **100 sampel lintas kelas** (25 PET RECLAIM, 25 HDPE RECLAIM, 25 PP ScanYourTrash, 25 non-plastik TACO — tanpa label kontaminasi resmi, dilaporkan distribusi ambang 0,70, **bukan akurasi**): *Full* = 29 bersih / 17 kotor / 54 `PERIKSA_MANUAL`; *Frozen* = 7 / 73 / 20; kesepakatan dua model hanya 46/100.
- **80 *crop* TACO berlabel manual** (40 bersih / 40 terkontaminasi, 77 foto unik, subset botol seimbang tutup 7/4 vs 7/4): *Full* akurasi 0,537 (43/80), *recall* kotor 0,375 (40/80 masuk `PERIKSA_MANUAL`); *Frozen* akurasi 0,562 (45/80), *recall* kotor 0,975 **tetapi bersih benar hanya 6/40** (jangan kutip 0,975 tanpa konteks ini).

Kesimpulan domain: internal 73,3% turun menjadi 53,7%–56,2% pada foto luar ruang internet. Performa di kantin Indonesia belum terbukti. Posisi aman saat ini: **TKT 3** (TKT 4 membutuhkan integrasi `best_jenis.pt` dan uji gabungan lewat `eval_gabungan_siap_pakai.py`). Uji penentu lapangan adalah foto sendiri 40/40 seimbang tutup (`uji-kontaminasi-eksternal/PROTOKOL-FOTO-SENDIRI-40-40.txt`).

## Catatan dataset & lisensi

- **MMoRWaD:** Kalaitzis dkk. (2026), *Data* 11(9), 234, DOI `10.3390/data11090234`. Foto tidak diunggah ulang ke repo publik. Verifikasi API Zenodo (24 Des 2026): `22100809` (v1) dan `22226868` (v2) berbagi *concept DOI* `10.5281/zenodo.18364274`. Pastikan tim menyamakan catatan lisensi sebelum klaim publik; dokumen ini tidak mengklaim dataset MMoRWaD berlisensi CC BY.
- **KNR – PET –7:** terverifikasi 24 Des 2026 di Mendeley Data (Le Thanh, DOI `10.17632/5x9bzrk9ch.2`, `CC BY 4.0`, 5.000+ botol PET Vietnam, RAR ~3,27 GB). Belum diunduh atau diuji karena kelasnya 7 sub-kategori industri PET (`B1`–`B6`), bukan biner bersih lawan kotor sisa makanan.
- **WaDaBa:** 4.000 foto berlabel resin, deformasi, tingkat kotor 0–3, tutup; butuh formulir persetujuan & kata sandi (belum dipakai).
- **SortWaste & CLICK:** tidak diunduh karena lisensi sumber resmi tidak jelas atau bertentangan.
- **Uji eksternal terverifikasi CC BY 4.0:** RECLAIM PET (`10.5281/zenodo.11065269`), RECLAIM HDPE (`10.5281/zenodo.11065210`), ScanYourTrash (`10.5281/zenodo.18768641`), arsip TACO (`10.5281/zenodo.3587843`; anotasi MIT; cek lisensi per foto sebelum redistribusi).
