# EcoSort AI — Bagian Orang 2 (Kontaminasi + Dashboard)

Bagian Muhammad Arsyad Arroyan: model deteksi kontaminasi bersih lawan
terkontaminasi, dashboard Waste Audit, uji eksternal, dan draf proposal.
Model jenis plastik (PET/HDPE/PP/non-plastik) adalah bagian Orang 1 (Zidan).

## Isi paket

- `role2_training_kontaminasi.ipynb` — notebook training kontaminasi (Colab GPU).
- `train_full_finetune.py` — script full fine-tuning yang benar-benar dijalankan di CPU.
- `HASIL-FULL-FINETUNING.txt` + `full_finetune_result.json` — hasil full fine-tuning.
- `HASIL-FROZEN-BACKBONE.txt` — hasil versi frozen-backbone + logistic regression.
- `dashboard/` — dashboard Waste Audit (`app.py`, `README.md`).
- `uji-eksternal/` — 100 sampel uji eksternal (25 PET, 25 HDPE, 25 PP,
  25 non-plastik), log CSV, ringkasan, dan catatan sumber PP.
- `uji-kontaminasi-eksternal/` — hasil uji kontaminasi eksternal (TACO 44 crop),
  bukti pencarian sumber, dan protokol foto sendiri 40/40.
- `proposal/` — draf proposal EcoSort AI (.md dan .txt).
- `ANALISIS-DATASET-PENGUJIAN-EKSTERNAL.txt` — analisis pemilihan sumber uji.
- `PERINTAH-PUSH.txt` — perintah git untuk push paket ini ke repo tim.

Foto dataset MMoRWaD sengaja TIDAK disertakan: lisensi record dataset
Zenodo-nya tidak tercantum, jadi fotonya tidak diunggah ulang ke repo publik.
Sampel uji eksternal disertakan karena sumbernya berlisensi terbuka
(RECLAIM CC BY 4.0, TACO CC BY 4.0, ScanYourTrash CC BY 4.0), lihat log CSV.

## Angka model kontaminasi

Data: MMoRWaD, split resmi train 2.583 (1.912 bersih / 671 kotor),
val 357, test 360, nol item bocor antar split.

Frozen-backbone MobileNetV3-Large + logistic regression:
- Val macro-F1 0,705
- Test macro-F1 0,646, akurasi 0,706, recall terkontaminasi 0,609

Full fine-tuning MobileNetV3-Large, 8 epoch, semua layer dilatih:
- Val macro-F1 0,6756 (epoch 8), val akurasi 0,7675
- Test macro-F1 0,6520, akurasi 0,7333 (264/360)
- Recall terkontaminasi 0,5172, precision terkontaminasi 0,4545
- Akurasi per tutup botol: bertutup 0,6784, tanpa tutup 0,7831
- Ambang PERIKSA_MANUAL dari val: 0,70 memberi 16,2% manual,
  akurasi lolos 0,7960; 0,80 memberi 29,4% manual, akurasi lolos 0,8214

Full fine-tuning menaikkan akurasi keseluruhan, frozen-backbone lebih kuat
di recall kotor. Dua-duanya dilaporkan apa adanya.

Uji kontaminasi eksternal (TACO, 44 crop terlabel manual, 22 bersih 22 kotor):
akurasi 50,0%, recall kotor 31,8%. Ini sinyal beda domain yang serius,
bukan vonis final: label manual satu penilai dan komposisi kategori antar
kelas tidak identik. Uji penentunya foto sendiri 40 bersih 40 kotor
seimbang tutup, protokolnya ada di folder uji-kontaminasi-eksternal.

## Cara jalan dashboard

Butuh Python 3 dan PyTorch CPU + Pillow.

```
cd dashboard
python app.py
```

Lalu buka http://127.0.0.1:8765

Upload foto, dashboard menampilkan rekomendasi PET_BERSIH / CUCI_DULU /
RESIDU / PERIKSA_MANUAL dari gabungan jenis dan kontaminasi, dengan slider
ambang keyakinan default 0,70, tabel audit, dan ekspor CSV.

Catatan jujur: model kontaminasi di dashboard adalah model nyata.
Model jenis masih dropdown manual terlabel "STUB / INPUT MANUAL" karena
bobot model jenis Orang 1 belum digabung ke dashboard ini. Jangan klaim
dropdown itu sebagai prediksi model.

## Keterbatasan

- Satu sumber data training (MMoRWaD, kondisi terkontrol Thessaloniki),
  belum terbukti di foto lapangan kantin Indonesia.
- Lisensi record dataset MMoRWaD di Zenodo tidak tercantum. Jangan klaim
  datasetnya CC BY; yang CC BY adalah artikel jurnalnya.
- Deteksi hanya kontaminasi visual dari foto. Bau, isi botol tertutup,
  dan kontaminasi kimia tidak terdeteksi.
- Kelas kotor minoritas (671 lawan 1.912 di train) dan ada jebakan tutup
  botol: bertutup 42,7% kotor lawan tanpa tutup 13,2% kotor di data,
  akurasi bertutup selalu lebih rendah di semua evaluasi.
- Uji eksternal empat kelas berasal dari tiga sumber berbeda dengan latar
  khas tiap sumber; label PP dari penyusun dataset, bukan kode 5 terbaca.
- KNR-PET-7 dari panduan referensi tim tidak terverifikasi keberadaannya;
  jangan ditulis sebagai fakta di laporan.
- Proposal masih punya penanda [PERLU DATA]: mitra industri, anggota
  afiliasi UPN Veteran Jawa Timur, dan angka finansial belum ada.
