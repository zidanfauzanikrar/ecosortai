# EcoSort AI — Waste Audit Dashboard (Versi Diperbarui, Lokal)

Dashboard web satu halaman untuk stasiun pemilahan berbantuan kamera (*assisted sorting*), bagian Orang 2 (Muhammad Arsyad Arroyan — Sustainable Industry Hack 2026).

> **Catatan:** Salinan ini disiapkan di luar clone repo GitHub (`ecosort-orang2-deliverables/dashboard/`) agar tidak mengubah repo tim tanpa perintah push.

## Cara jalan

Memerlukan Python 3, PyTorch CPU, dan Pillow (tanpa Flask/FastAPI):

```sh
cd dashboard
python3 app.py --port 8765
```

Buka `http://127.0.0.1:8765`. Untuk uji mandiri logika tanpa server:

```sh
python3 app.py --selftest
```

## Status jujur: nyata vs stub

| Komponen | Status default | Catatan teknis |
|---|---|---|
| Model kontaminasi (`bersih` / `terkontaminasi`) | **NYATA** bila `../best_kontaminasi_full.pt` tersedia (`ECOSORT_MODEL`) | MobileNetV3-Large *full fine-tuning* (`weights_only=True`), MMoRWaD *test acc* 0,7333, *macro-F1* 0,6520, *recall* kotor 0,5172. Bila file `.pt` tidak ada, `/api/health` membalas `nyata: false` dan `/api/predict` membalas HTTP `503`. |
| Model jenis plastik (`PET`/`HDPE`/`PP`/`non-plastik`) | **STUB / INPUT MANUAL** sampai `../best_jenis.pt` tersedia (`ECOSORT_JENIS_MODEL`) | Titik integrasi `load_jenis_model()` dan `predict_jenis()` sudah siap (`weights_only=True`). Selama bobot Zidan belum ada, dropdown tetap berlabel `STUB / INPUT MANUAL` dan API membawa `jenis_nyata: false`. |

## Daftar 6 hal yang dibutuhkan dari Orang 1 (Zidan) untuk integrasi

1. File bobot model jenis (`best_jenis.pt`, `state_dict` murni atau dict `{"state_dict": ..., "classes": [...]}`).
2. Konfirmasi arsitektur dan jumlah kelas (`MobileNetV3-Large`, 4 kelas).
3. Urutan label kelas persis (tercatat di `role1_training.ipynb`: `['HDPE', 'PET', 'PP', 'non_plastik']`).
4. Ukuran masukan citra (`224×224`).
5. Parameter normalisasi (ImageNet mean `[0.485, 0.456, 0.406]`, std `[0.229, 0.224, 0.225]`).
6. Contoh 1 gambar uji beserta prediksi benarnya untuk verifikasi silang sesudah integrasi.

### Cara aktifkan bobot Zidan begitu file diterima

```sh
ECOSORT_MODEL=/path/ke/best_kontaminasi_full.pt \
ECOSORT_JENIS_MODEL=/path/ke/best_jenis.pt \
ECOSORT_JENIS_CLASSES=HDPE,PET,PP,non_plastik \
python3 app.py --port 8765
```

Setelah aktif, jalankan pengujian gabungan pada 100 sampel `uji-eksternal/` dan laporkan distribusi rekomendasi serta akurasi hanya untuk kelas yang memiliki label resmi.

## Kontrak keluaran & endpoint

- `GET /` — UI satu halaman datar (tanpa emoji, tanpa gradien, tanpa glassmorphism), chip status jujur, area seret-letakkan foto, panduan foto, kartu arti 4 keputusan, bar skor bersih vs terkontaminasi, ringkasan audit (total + jumlah & persen per status + persen terkontaminasi), tabel audit, ekspor CSV, kartu keterbatasan, alasan nilai rupiah tidak dihitung.
- `GET /api/health` — status nyata vs stub kedua model dan ambang default (`0,70`).
- `POST /api/predict` — multipart (`file`, `jenis_stub`, `ambang`), mengembalikan rekomendasi, skor, `kontaminasi_json` (`{"kontaminasi": {"status": "BERSIH|TERKONTAMINASI", "skor_keyakinan": 0.0}}`), dan mencatat ke `data/audit.csv`.
- `GET /api/audit` — daftar baris audit (JSON).
- `GET /api/export.csv` — unduh CSV audit (`ecosort-audit.csv`).

## Keterbatasan

- Hanya mendeteksi kontaminasi **visual** dari foto (bau, isi botol tertutup, kontaminasi kimia tidak terdeteksi).
- Beda domain besar: internal MMoRWaD 73,3% vs eksternal 80 *crop* TACO 53,7%–56,2%.
- Audit masih berupa berkas CSV lokal satu pengguna (belum basis data multi-petugas / *deploy* daring).
- Nilai jual rupiah sengaja tidak dihitung karena harga beli pengepul mitra lokal belum diukur.
