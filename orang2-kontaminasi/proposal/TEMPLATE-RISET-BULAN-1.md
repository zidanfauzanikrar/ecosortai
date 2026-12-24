# Template Siap Pakai: Konfirmasi Panitia, Integrasi Tim & Riset Lapangan Bulan 1 — EcoSort AI

**Catatan kejujuran:** Dokumen ini berisi *template* kosong dan draf pesan siap kirim — belum memuat hasil wawancara, angka timbangan, harga pengepul, maupun nama lengkap anggota lain. Isi hanya dengan data nyata sebelum dipindahkan ke proposal atau dikirim ke panitia.

---

## 1. Draf Email / WhatsApp Konfirmasi ke Panitia (Kirim Hari Ini — 24 Des 2026)

**Tujuan resmi (sumber: `https://hackathonupnvjt.id/`, diakses 24 Des 2026):**
- Email: `hackathonupnvjt2026@gmail.com` (sekretariat STP: `stp@upnjatim.ac.id`)
- Narahubung WhatsApp: Ridho (`+62 896-8080-7887`), Maya (`+62 813-2754-6445`), Ica (`+62 813-5723-8423`)

**Subjek Email:** `Konfirmasi Teknis Pendaftaran Tim EcoSort AI — Sustainable Industry Hack 2026 (Track 2)`

```text
Yth. Panitia Sustainable Industry Hack 2026
Science and Technology Park UPN "Veteran" Jawa Timur

Halo Kak/Bapak/Ibu Panitia,
Perkenalkan kami dari tim EcoSort AI (beranggotakan 5 mahasiswa, Track 2: Smart Waste Factory).
Sebelum mengunggah berkas proposal sebelum batas 25 Desember 2026, kami mohon konfirmasi singkat untuk empat hal berikut:

1. Syarat afiliasi UPN "Veteran" Jawa Timur: pada laman FAQ resmi (hackathonupnvjt.id/faq) tertulis bahwa pendaftaran terbuka tanpa kewajiban memiliki anggota dari UPN "Veteran" Jawa Timur. Mohon konfirmasi apakah ketentuan tersebut berlaku final dibandingkan versi berkas PDF buku pedoman yang mungkin berbeda.
2. Halaman sampul proposal: template sampul menampilkan Ketua + 2 anggota, sedangkan tim kami beranggotakan 5 orang. Apakah kami diperbolehkan menambahkan baris Anggota 3 dan Anggota 4 pada sampul?
3. Kelengkapan dokumen unggah: selain proposal PDF (≤ 5 MB) dan Surat Pernyataan resmi, apakah ada berkas tambahan lain (mis. gabungan KTM/KTP dalam satu PDF atau format penamaan berkas khusus)?
4. Jam tutup pasti penerimaan proposal pada tanggal 25 Desember 2026 (WIB) di app.hackathonupnvjt.id.

Terima kasih banyak atas waktu dan bantuannya.

Salam hormat,
[Nama Ketua Tim] — [Asal Universitas]
Kontak WhatsApp: [Nomor HP Ketua]
```

---

## 2. Draf WhatsApp ke Zidan (Orang 1) — 6 Spesifikasi Integrasi & Rapikan Notebook

```text
Dan, biar gw bisa langsung nyambungin model jenis lu ke dashboard + jalanin eval gabungan 100 sampel buat naik ke TKT 4 (dan gw udah nyiapin skrip eval_gabungan_siap_pakai.py yang tinggal jalan), gw butuh 6 hal ini dari lu ya:

1. File bobot `best_jenis.pt` (kirim link Drive/file, aman karena load pakai weights_only=True — kalau isinya bukan state_dict murni, bilang ya).
2. Konfirmasi arsitektur (MobileNetV3-Large) & jumlah kelas = 4.
3. Urutan label kelas persis (cek apakah alfabetis `['HDPE', 'PET', 'PP', 'non_plastik']`).
4. Ukuran input (224x224?).
5. Normalisasi (ImageNet mean/std?).
6. 1 contoh gambar uji + label prediksi benar biar gw bisa cek silang output dashboard.

Tambahan opsional pas sempat:
- Di commit `4868111` `role1_training.ipynb`, Cell 1 baris ringkasan akurasi 0,839 & macro-F1 0,815 masih tampil dua kali dan sel Drinking Waste sempat cetak `ditambahkan 0` waktu di-rerun (total turun ke 4.499). Enaknya dirapiin biar rapi pas arsip final.
- Cek lisensi halaman Roboflow "Mau ke Bandung" (v4).
```

---

## 3. Blok Sampul 5 Anggota Siap Isi (Jangan Tulis NIK/KTM di Grup!)

> **Peringatan privasi:** Foto KTM/KTP kelima anggota dikirim **japri langsung ke ketua tim**, jangan pernah diunggah ke grup WhatsApp umum, Google Docs publik, atau repositori GitHub.

| Peran Tim | Nama Lengkap | NIM | Program Studi | Universitas | Kompetensi Utama |
|---|---|---|---|---|---|
| Ketua Tim | `[ISI]` | `[ISI]` | `[ISI]` | `[ISI]` | `[Teknis / Bisnis / Domain Limbah]` |
| Anggota 1 (Orang 1) | Zidan Fauzan Ikrar | `[ISI]` | `[ISI]` | `[ISI]` | Teknis (Model jenis plastik) |
| Anggota 2 (Orang 2) | Muhammad Arsyad Arroyan | `[ISI]` | Bisnis Digital | Universitas Negeri Jakarta | Teknis & Bisnis (Model kontaminasi, dashboard, draf) |
| Anggota 3 | `[ISI]` | `[ISI]` | `[ISI]` | `[ISI]` | `[ISI]` |
| Anggota 4 | `[ISI]` | `[ISI]` | `[ISI]` | `[ISI]` | `[ISI]` |
| Dosen Pembimbing *(opsional)* | `[ISI bila ada]` | `[NIP/NIDN]` | `[ISI]` | `[ISI]` | Pembimbing |

---

## 4. Panduan Wawancara Calon Pengguna / *Problem Owner* (Min. 3–5 Narasumber)

> **Catatan keselarasan lomba:** Di situs resmi Track 5 (`hackathonupnvjt.id`), validasi mensyaratkan wawancara dengan **minimal 3–5 calon pengguna atau *problem owner* nyata**. Untuk Track 2, data ini juga mengisi *kelayakan pasar*, *kualitas rencana*, dan *potensi adopsi* (bobot 20%).

**Profil target:** Pengelola kantin kampus, pemilik UMKM makanan/minuman bervolume harian stabil, pengurus bank sampah, atau petugas TPS 3R.

**Data dasar wawancara:**
- Tanggal & jam: `[ISI]` | Kota: `[ISI]` | Lokasi & jenis usaha: `[ISI]`
- Jabatan narasumber: `[ISI]` (izin dikutip secara anonim/terbuka: `[Ya / Tidak]`)

**Daftar 8 pertanyaan inti:**
1. Kira-kira berapa kemasan plastik (botol/gelas/wadah makan) yang terkumpul per hari di sini, dan siapa yang bertugas membuang atau memilahnya?
2. Bagaimana alur pemilahan sekarang (dicampur semua, dipisah botol saja, atau ada petugas sortir)?
3. Bagian mana yang paling bikin ribet: membedakan jenis plastik, sisa makanan/minyak/cairan, bau, atau petugas malas memilah?
4. Selama ini kemasan plastik tersebut berakhir ke mana (pengepul, bank sampah, TPA)? Apakah ada harga jual bersih vs kotor yang berbeda? *(Catat angka + tanggal jika ada!)*
5. Apakah petugas pernah bingung membedakan PET, HDPE, dan PP? Seberapa sering kemasan bersih akhirnya tercampur kotor dan ditolak pengepul?
6. Kalau ada stasiun meja dengan kamera HP + layar yang langsung kasih saran besar (`PET_BERSIH` / `CUCI_DULU` / `RESIDU` / `PERIKSA_MANUAL`) plus log CSV harian, apakah alur kerja itu realistis? Berapa detik maksimal per kemasan yang masih diterima petugas?
7. Nilai tambah apa yang paling dicari: mengurangi biaya angkut sampah, menaikkan harga jual bahan bersih, atau punya laporan audit sampah (CSV/PDF) buat laporan kampus/brand?
8. Apakah bersedia ikut uji coba gratis 1–2 minggu? Kalau sistem terbukti berguna setelah uji coba, skema mana yang paling masuk akal (beli unit sekali, sewa bulanan, bagi hasil penjualan bahan, atau hanya butuh laporan audit)?

**Ringkasan bukti wawancara (isi sesudah wawancara selesai):**
- Masalah utama yang berulang: `[ISI]`
- Kesediaan pilot (jumlah yang bilang Ya/Mungkin/Tidak): `[ISI]`
- Waktu sortir maksimal yang bisa diterima: `[ISI detik/item]`

---

## 5. Lembar Penimbangan Volume & Kontaminasi Lokasi (3–7 Hari)

Salin tabel ini ke Google Sheets. Timbang memakai timbangan dapur digital (gram) pada jam pengosongan harian yang sama. **Wajib pakai sarung tangan tahan cairan & cuci tangan sesudahnya.**

| Tanggal | Lokasi | Jenis Kemasan | Jumlah Item | Total Berat Kotor (g) | Berat Bersih Setelah Dikosongkan (g) | Item Kotor Visual | Item Bertutup (khusus botol) | Tujuan Akhir Aktual | Catatan |
|---|---|---|---:|---:|---:|---:|---:|---|---|
| `2026-__-__` | `[ISI]` | PET (botol bening) | | | | | | `[TPA/Pengepul/Bank Sampah]` | |
| `2026-__-__` | `[ISI]` | HDPE (botol susu/sabun) | | | | | | | |
| `2026-__-__` | `[ISI]` | PP (gelas/wadah makan/tutup) | | | | | | | |
| `2026-__-__` | `[ISI]` | Non-plastik (kaleng/kaca/karton) | | | | | | | |

**Rumus Google Sheets siap tempel:**
- Massa rata-rata per item (kg): `=(Berat_Bersih_Total_g / 1000) / Jumlah_Item`
- Persentase kontaminasi (%): `=(Item_Kotor_Visual / Jumlah_Item) * 100`

---

## 6. Lembar Survei Harga Pengepul / Bank Sampah Lokal (2–3 Lokasi)

**Catatan kejujuran:** Selalu cantumkan **kota, tanggal, syarat kebersihan, dan volume minimum pengambilan** — harga *bale* pabrik besar **bukan** harga titik kumpul kantin.

| Tanggal | Kota / Nama Pengepul atau Bank Sampah | Jenis Bahan | Harga Bersih (Rp/kg) | Harga Kotor/Campur (Rp/kg) | Syarat Kebersihan (tutup/label/cuci) | Volume Min. Jemput (kg) | Bisa Keluarkan Nota? |
|---|---|---|---:|---:|---|---:|---|
| `2026-__-__` | `[ISI]` | PET botol bening | | | | | `[Ya/Tidak]` |
| `2026-__-__` | `[ISI]` | HDPE rigid | | | | | `[Ya/Tidak]` |
| `2026-__-__` | `[ISI]` | PP gelas/wadah | | | | | `[Ya/Tidak]` |
| `2026-__-__` | `[ISI]` | Campuran bernilai | | | | | `[Ya/Tidak]` |

---

## 7. Daftar Belanja / Inventaris Perangkat Stasiun Purwarupa (CapEx & OpEx)

Pisahkan barang yang **sudah dimiliki tim** (Rp0 kas baru, tetap catat nilai wajarnya) vs **harus dibeli** (lampirkan tautan toko/katalog + tanggal cek harga).

| Komponen | Milik Tim / Beli Baru | Spesifikasi | Harga Satuan (Rp) | Sumber/Toko & Tanggal | Umur Pakai Est. (Bln) |
|---|---|---|---:|---|---:|
| HP / Webcam USB | `[ISI]` | `[ISI]` | | | |
| Laptop / Mini PC lokal | `[ISI]` | `[ISI]` | | | |
| Dudukan / Stand kamera + lampu LED tetap | `[ISI]` | `[ISI]` | | | |
| Latar polos abu-abu/putih matte | `[ISI]` | `[ISI]` | | | |
| 4 wadah pilah berlabel + sarung tangan K3 | `[ISI]` | `[ISI]` | | | |
| Listrik & internet cadangan (OpEx/bln) | OpEx | `[kWh/paket]` | | | — |

---

## 8. Peta Cepat Protokol Foto Sendiri (40 Bersih / 40 Terkontaminasi Seimbang Tutup)

- Target total: **80 foto** (`40 bersih`, `40 terkontaminasi`), **satu latar polos tetap**, **satu sumber cahaya tanpa flash**, jarak HP **30–40 cm**, objek memenuhi **50–70%** bingkai.
- Kuota per kelas kebersihan: **16 botol plastik (8 bertutup, 8 tanpa tutup)** + **8 gelas plastik** + **8 wadah makanan plastik** + **8 kaleng/karton/stoples**.
- Verifikasi label: minta **penilai kedua** memberi label tanpa melihat prediksi model.
- Cek dulu pakai `eval_gabungan_siap_pakai.py` (jangan dicampur dengan data TACO 44 atau 80!).
