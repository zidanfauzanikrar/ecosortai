# EcoSort AI: Pemilahan Kemasan Plastik Berbantuan Kamera dengan Deteksi Jenis dan Kontaminasi Visual

**Proposal Awal Sustainable Industry Hack 2026**  
Tema: *Sinergi Deeptech untuk Mendorong Hilirisasi Inovasi Waste to Value*  
Sub-tema: **Track 2: Smart Waste Factory**  
Judul singkat formulir: *EcoSort AI, Stasiun Sortir Terbantu dan Audit Sampah Plastik Kantin*

> **Catatan draf (hapus sebelum unggah):** Seluruh angka berasal dari keluaran terverifikasi repo `zidanfauzanikrar/ecosortai` (branch `main`: `4868111` bagian Zidan, `91e099d` PR #1 Orang 2), kerangka `.docx` Zidan, dan bahan riset tim. Bagian yang belum ada tetap ditandai `[PERLU DATA]` atau `[PERLU RUJUKAN]` dan dirangkum dalam Checklist Tim di akhir.

---

## Halaman Sampul

- **Ketua tim:** [PERLU DATA: nama ketua, NIM, program studi, universitas]
- **Anggota 1 (Orang 1):** Zidan Fauzan Ikrar — [PERLU DATA: NIM, program studi, universitas]
- **Anggota 2 (Orang 2):** Muhammad Arsyad Arroyan — Universitas Negeri Jakarta, Bisnis Digital [PERLU DATA: NIM]
- **Anggota 3–4:** [PERLU DATA: nama, NIM, program studi, universitas anggota keempat & kelima]
- **Institusi pengusul:** [PERLU DATA: institusi ketua tim]
- **Kota, bulan tahun:** [PERLU DATA: kota], Desember 2026

---

## Ringkasan

EcoSort AI adalah stasiun pemilahan berbantuan kamera (*assisted sorting*) yang dilengkapi *dashboard* audit sampah untuk kemasan plastik bekas pakai di kantin, UMKM makanan, atau titik pengumpulan berpetugas. Petugas meletakkan satu kemasan di depan kamera, lalu dua model visi komputer MobileNetV3-Large bekerja berurutan. Model pertama mengenali jenis kemasan (PET, HDPE, PP, atau non-plastik), sedangkan model kedua menilai kebersihan visual kemasan (bersih atau terkontaminasi) beserta skor keyakinannya. Gabungan keduanya menghasilkan empat rekomendasi tindakan yang tegas: `PET_BERSIH`, `CUCI_DULU`, `RESIDU`, atau `PERIKSA_MANUAL` bila keyakinan model berada di bawah ambang validasi. Sistem ini tidak menggerakkan aktuator mekanis; petugas tetap yang memindahkan kemasan ke wadah.

Pemisahan dua model disengaja karena pertanyaan mengenai jenis resin tidak cukup untuk menentukan kelayakan daur ulang. Kemasan PET yang masih memuat sisa makanan atau noda minyak basah tetap menurunkan mutu bahan terkumpul dan menambah beban pencucian di fasilitas pengolah, sementara kemasan bersih yang salah wadah mencemari aliran polimer lain. Setiap pemeriksaan tercatat ke log audit berbasis CSV yang memuat jumlah item, komposisi jenis, persentase terkontaminasi, serta porsi pemeriksaan manual.

Kedua model sudah dilatih dan dievaluasi pada data uji terpisah. Model jenis (Orang 1) mencapai akurasi uji 0,839 dan *macro-F1* 0,815 pada 304 sampel MMoRWaD (diagnostik tanpa *tube* pasta gigi: akurasi 0,867 dan *macro-F1* 0,849 pada 279 sampel), dengan kelemahan utama pada *tube* HDPE. Pada pengujian lintas sumber, model jenis mencapai 95,0% benar pada PET dan 61,7% pada HDPE dari 600 *crop* ban berjalan (Kaggle), serta mengenali 98,8% non-plastik tetapi hanya 35,0% plastik pada 600 *crop* Roboflow “Mau ke Bandung”. Model kontaminasi (Orang 2) yang dilatih pada 3.300 sampel MMoRWaD menghasilkan *macro-F1* validasi 0,705, akurasi uji 0,706, dan *recall* terkontaminasi 0,609 pada versi *frozen-backbone*, serta *macro-F1* validasi 0,6756, akurasi uji 0,7333, dan *recall* terkontaminasi 0,5172 pada versi *full fine-tuning*. Pengujian eksternal 80 *crop* TACO berlabel manual menunjukkan penurunan akurasi kontaminasi ke 0,537–0,562 akibat pergeseran domain.

Bukti tersebut menempatkan EcoSort AI secara aman pada Tingkat Kesiapan Teknologi (TKT) 3 (bukti konsep laboratorium); klaim TKT 4 menunggu penggabungan bobot model jenis ke *dashboard* dan pengujian ujung ke ujung. Seluruh kekurangan yang belum terisi—termasuk konfirmasi silang syarat afiliasi UPN “Veteran” Jawa Timur (laman FAQ resmi tidak mewajibkan anggota UPN, tetap perlu dicocokkan dengan PDF buku pedoman), Surat Pernyataan pendaftaran, identitas lengkap lima anggota, lokasi sasaran dan *problem owner* nyata, wawancara calon pengguna, massa rata-rata kemasan, harga pengepul lokal, biaya perangkat, serta titik impas—ditulis terang dengan penanda `[PERLU DATA]` dan dirangkum dalam *checklist* terurut di akhir dokumen.

**Kata kunci:** pemilahan plastik, kontaminasi visual, MobileNetV3-Large, *assisted sorting*, ekonomi sirkular, audit sampah.

## Bab 1. Pernyataan Masalah

### 1.1 Latar belakang nasional dan urgensi lokasi sasaran

Timbulan sampah nasional Indonesia pada tahun 2023 tercatat sebesar 56,63 juta ton, dengan baru 39,01% yang dikelola secara layak, menurut data Sistem Informasi Pengelolaan Sampah Nasional (SIPSN) yang disampaikan dalam Rakornas Pengelolaan Sampah (KLH/BPLH, 2025). Pada catatan ringkasan SIPSN yang sama, porsi sampah plastik berada di sekitar 10,8 juta ton atau 19,16% dari total timbulan, sedangkan tingkat daur ulang nasional secara umum (lintas semua jenis sampah, bukan khusus plastik) berada di kisaran 22%. Data SIPSN tahun 2024 tercatat lebih kecil karena perbedaan cakupan pelapor daerah, sehingga kedua tahun tidak dibandingkan secara mentah dalam proposal ini; angka basis lama 64 juta ton atau 12% juga tidak dicampur dengan basis 19,16% SIPSN.

Di tingkat kawasan yang padat aktivitas konsumsi, komposisi sampah plastik cukup menonjol. Audit sampah kampus selama 8 hari pada 40 titik pengumpulan di Institut Pertanian Bogor (IPB) Dramaga—mengikuti pola SNI 19-3964-1994—mencatat rata-rata timbulan 3,25 ton per hari di TPST Taman Semangat atau sekitar 0,13 kg per orang per hari, dengan proporsi plastik mencapai 17–44% berat bergantung pada zona sumber (Febrita dkk., 2026). Kawasan seperti kantin, UMKM makanan, dan titik pengumpulan berpetugas menjadi simpul awal yang menentukan apakah kemasan plastik masuk ke jalur daur ulang dalam kondisi bersih atau justru tercampur residu.

Petugas dan pengelola titik pengumpulan kemasan plastik bekas pakai [PERLU DATA: sebut lokasi sasaran konkret, misalnya kantin kampus, UMKM makanan, atau fasilitas mitra, beserta nama pengelolanya] saat ini memilah kemasan secara manual berdasarkan pengamatan mata dan kebiasaan petugas. Kemasan yang bentuknya serupa kerap berbeda jenis polimernya, sedangkan sisa makanan, saus, atau cairan baru disadari setelah terkumpul dalam satu karung. [PERLU DATA: bukti lapangan dari lokasi sasaran berupa jumlah kemasan per hari, komposisi awal, dan perkiraan proporsi salah pilah atau residu berdasarkan pengamatan maupun wawancara petugas.]

Pada tataran program, Sustainable Industry Hack 2026 diarahkan ke hilirisasi inovasi *waste to value* yang siap diuji bersama *problem owner*, dan PT Siklus Karya Global (Robries) tercantum sebagai mitra program di bidang limbah plastik. Hingga proposal ini disusun, PT Siklus Karya Global (Robries) **belum** menjadi mitra tim EcoSort AI. [PERLU DATA: status komunikasi nyata dengan calon *problem owner* atau mitra lokasi dan tanggapan mereka.]

### 1.2 Mengapa jenis plastik dan kontaminasi visual harus dibaca bersamaan

Aliran daur ulang plastik peka terhadap dua hal sekaligus: ketepatan pemisahan polimer (PET, HDPE, PP) dan kebersihan permukaan atau isi kemasan. Residu makanan yang menempel pada kemasan membuat daur ulang mekanis jauh lebih sulit. Penelitian Tretsiakova-McNally dkk. (2023) menguji metode pembersihan kering (*dry-cleaning*) mekanis untuk kemasan plastik terkontaminasi sisa makanan dan melaporkan pelepasan sisa sebesar 93–97% pada proses *proof-of-concept* tersebut; dalam tinjauannya, artikel yang sama mengutip angka kebutuhan air pencucian konvensional sekitar 40 L/kg plastik serta hingga 66.000 L/ton untuk PET sebagai konteks beban air (angka air ini merupakan kutipan di dalam artikel, bukan pengukuran langsung EcoSort AI).

Dari sisi pemrosesan citra, memisahkan tahap deteksi kontaminasi dari pengenalan jenis sejalan dengan pendekatan Miski dan Bafail (2025) yang merancang detektor khusus botol PET terkontaminasi cairan menggunakan YOLOv8l sebelum masuk proses pemilahan lanjut. Karena itu, EcoSort AI tidak berhenti pada label resin. Kemasan yang jenisnya terbaca tetapi tampak kotor diarahkan untuk dicuci terlebih dahulu, sedangkan kemasan dengan tingkat keyakinan model di bawah ambang diarahkan ke pemeriksaan manual agar tidak salah aliran.

### 1.3 Batas masalah dan kanvas pernyataan masalah

Ruang lingkup tahap awal dibatasi secara sadar agar klaim tetap selaras dengan bukti yang sudah diuji:

1. Satu kemasan dalam satu foto. Sistem belum menangani tumpukan kemasan yang saling menutupi.
2. Kelas jenis plastik mengikuti keluaran Model 1 (Orang 1): `HDPE`, `PET`, `PP`, dan `non_plastik`. Plastik lain seperti PVC, LDPE, PS, komposit, dan film berlapis belum memiliki kelas tersendiri.
3. Deteksi kontaminasi terbatas pada **kontaminasi visual** dari foto RGB: sisa makanan atau minuman yang terlihat, noda minyak atau saus yang menempel, dan cairan tersisa yang tampak mata. Bau, isi di dalam botol tertutup atau buram, serta kontaminasi kimia **tidak** terdeteksi.
4. Keluaran sistem berupa rekomendasi wadah dan log audit. Pemindahan fisik kemasan ke wadah tetap dikerjakan petugas (*assisted sorting*, bukan pemilahan otomatis).
5. Lokasi pemakaian awal adalah titik pengumpulan yang dijaga petugas (kantin, UMKM makanan, atau fasilitas pemilahan skala kecil), bukan tempat sampah umum tanpa pengawasan. [PERLU DATA: konfirmasi kesepakatan fokus lokasi awal antara kantin/UMKM berpetugas dan fasilitas pemilahan bersama calon *problem owner*.]

| Komponen Kanvas | Isian Tim EcoSort AI |
| --- | --- |
| Masalah spesifik | Kemasan plastik bekas pakai tercampur menurut jenis resin dan kebersihan; pemilahan manual rawan meloloskan kemasan kotor atau salah wadah. |
| Pihak terdampak | Pengelola dan petugas titik pengumpulan kemasan plastik. [PERLU DATA: nama lokasi sasaran dan pengelola konkret.] |
| Dampak bila dibiarkan | Mutu bahan terkumpul turun, beban pencucian dan sortir ulang meningkat, dan sebagian kemasan layak daur ulang berakhir sebagai residu. [PERLU DATA: besaran dampak kuantitatif di lokasi sasaran.] |
| Alasan penting sekarang | Rendahnya porsi pengelolaan sampah layak nasional (39,01% pada data SIPSN 2023) dan arah program menuju hilirisasi *waste to value*. [PERLU DATA: alasan urgensi spesifik dari calon lokasi.] |
| Bukti awal yang sudah ada | Dua model visi komputer teruji terpisah pada data uji MMoRWaD dan uji eksternal internet, plus purwarupa *dashboard Waste Audit* (Bab 4). Data lapangan lokasi sasaran belum ada. |

## Bab 2. Solusi yang Diusulkan

### 2.1 Alur kerja stasiun sortir berbantuan kamera

EcoSort AI dirancang agar alur kerja petugas tetap singkat dan tidak membutuhkan pemasangan aplikasi khusus di telepon genggam:

1. Petugas meletakkan satu kemasan di area foto berlatar polos tetap, lalu mengunggah atau memotretnya melalui halaman web *dashboard Waste Audit* di peramban.
2. Model 1 (jenis plastik) membaca kategori polimer, sementara Model 2 (kontaminasi visual) membaca status `BERSIH` atau `TERKONTAMINASI` beserta skor keyakinan.
3. Antarmuka menampilkan rekomendasi tindakan berukuran besar dengan warna datar yang jelas: `PET_BERSIH` (masuk jalur daur ulang PET), `CUCI_DULU` (bersihkan sebelum masuk proses daur ulang), `RESIDU` (non-plastik atau HDPE/PP bersih yang keluar dari jalur PET untuk dipisahkan manual), atau `PERIKSA_MANUAL` bila keyakinan model di bawah ambang.
4. Petugas memindahkan kemasan ke wadah sesuai rekomendasi atau memeriksa langsung apabila berstatus `PERIKSA_MANUAL`.
5. Setiap unggahan otomatis tercatat pada tabel audit dan ringkasan sesi (total item, jumlah dan persentase per status, serta persentase terkontaminasi), siap diekspor ke format CSV.

Ambang `PERIKSA_MANUAL` ditetapkan dari data validasi, bukan tebakan. Pada model kontaminasi versi *full fine-tuning* (n validasi = 357), ambang 0,70 menahan 16,2% sampel untuk pemeriksaan manual dan menghasilkan akurasi 0,7960 pada sampel yang lolos; ambang 0,80 menaikkan akurasi lolos menjadi 0,8214 dengan 29,4% pemeriksaan manual. Pada versi *frozen-backbone*, ambang 0,70 menghasilkan akurasi lolos 0,850 tetapi mengirim 49,6% sampel ke pemeriksaan manual (ambang 0,60 menurunkan beban manual ke 25,8% dengan akurasi lolos 0,811). [PERLU DATA: keputusan tim mengenai ambang akhir berdasarkan beban kerja manual yang diterima petugas di lokasi sasaran.]

### 2.2 Arsitektur dua model dan kontrak data

Kedua model memakai tulang punggung MobileNetV3-Large pralatih ImageNet dengan masukan citra 224×224 piksel (Howard dkk., 2019). Arsitektur ini dipilih karena bobotnya ringan untuk komputasi CPU biasa tanpa kartu grafis khusus, sesuai kebutuhan perangkat sederhana di titik pengumpulan. Sebagai perbandingan literatur sistem *edge*, Firdaus dkk. (2025) menjalankan detektor YOLO11n pada Raspberry Pi 5 (format NCNN) dan mencapai 8,90 FPS serta latensi 110 ms untuk dua kelas (plastik dan logam, bukan deteksi kontaminasi). Perbandingan itu menunjukkan kelayakan komputasi lokal skala kecil, meski kecepatan inferensi EcoSort AI di perangkat keras sasaran belum diuji langsung. [PERLU DATA: spesifikasi perangkat keras sasaran dan hasil uji latensi inferensi EcoSort AI pada perangkat tersebut.]

Sebelum pelatihan kontaminasi dimulai, definisi label dikunci dan dipakai konsisten pada seluruh tahap evaluasi:

- **`BERSIH`:** kemasan kosong, tidak ada sisa makanan atau minuman terlihat, dan tidak ada noda minyak basah menempel.
- **`TERKONTAMINASI`:** sisa makanan atau minuman terlihat, noda minyak atau saus menempel, atau cairan tersisa.
- **`RAGU`:** sampel ambigu tidak dipaksa masuk salah satu kelas dan dikeluarkan dari pelatihan.

Keluaran model kontaminasi mengikuti kontrak JSON `{"kontaminasi": {"status": "BERSIH|TERKONTAMINASI", "skor_keyakinan": 0.0}}`. Nilai skor keyakinan di bawah ambang otomatis diterjemahkan menjadi `PERIKSA_MANUAL` oleh logika keputusan *dashboard*.

### 2.3 Dashboard Waste Audit dan status integrasi saat ini

*Dashboard Waste Audit* (`orang2-kontaminasi/dashboard/app.py`) dibangun memakai pustaka baku Python `http.server`, PyTorch CPU, dan Pillow tanpa kerangka web tambahan. Antarmuka dirancang satu halaman sederhana dengan warna datar—tanpa emoji, gradien, maupun efek *glassmorphism*—agar mudah dibaca petugas di layar kecil maupun laptop. Komponen utamanya meliputi *chip* status jujur di bagian atas, area seret-letakkan foto beserta panduan pemotretan, kartu arti empat keputusan sortir, hasil gabungan berwarna datar per status, batang skor bersih lawan terkontaminasi, ringkasan audit (total, jumlah dan persentase per status, serta persentase terkontaminasi), tabel log audit, ekspor CSV, dan kartu keterbatasan sistem.

Status kejujuran integrasi saat proposal diajukan adalah sebagai berikut. **Model kontaminasi sudah nyata** dan dimuat dari `best_kontaminasi_full.pt` (*weights_only=True*) pada mesin kerja Orang 2; bukti uji unggah foto `PET_01_frame0.jpg` menghasilkan `PERIKSA_MANUAL` (skor bersih 0,5876; terkontaminasi 0,4124; di bawah ambang 0,70), tercatat di tabel audit dan ekspor CSV. Sebaliknya, **model jenis plastik masih berstatus `STUB / INPUT MANUAL`** (API membawa `jenis_nyata: false`) karena berkas bobot `best_jenis.pt` dari Orang 1 belum tersedia untuk digabung. Titik integrasi `load_jenis_model()` dan `predict_jenis()` telah disiapkan pada salinan lokal *dashboard* versi terbaru sehingga tinggal diaktifkan begitu enam spesifikasi dari Orang 1 diterima (Lampiran B).

*Dashboard* juga **sengaja tidak menampilkan hitungan nilai jual rupiah**. Alasan keterbukaan ini ditulis langsung di antarmuka: harga beli mitra lokal, massa rata-rata kemasan, dan volume lokasi belum diukur langsung sehingga menampilkan angka rupiah berisiko menyesatkan pengguna.

### 2.4 Posisi kebaruan dan pembanding literatur

Kebaruan yang diajukan bukan pada penemuan arsitektur jaringan saraf baru, melainkan pada kontribusi implementasi yang menggabungkan tiga unsur dalam satu alur kerja ringan berpetugas: pengenalan jenis polimer, penilaian kontaminasi visual sebagai tahap terpisah sebelum rekomendasi wadah, dan pencatatan audit per sesi yang dapat diekspor sebagai CSV. Pencarian literatur awal belum menemukan jurnal yang secara spesifik membahas *dashboard* audit sampah kantin atau UMKM dengan kombinasi tersebut; namun tim tidak mengklaim secara mutlak bahwa penelitian serupa sama sekali tidak ada.

| Referensi Pembanding | Cakupan & Hasil yang Dilaporkan | Posisi terhadap EcoSort AI |
| --- | --- | --- |
| Miski dan Bafail (2025) | YOLOv8l deteksi botol PET terkontaminasi cairan, 7.130 citra kustom (augmentasi dari 684 latih); mAP@0,5 93%, *precision* 89%, *recall* 88%. | Bukti kelayakan pendekatan pemisahan deteksi kontaminasi. Bukan target angka EcoSort AI karena dataset dan tugasnya terbatas pada cairan botol PET. |
| Ren, Li, dan Gao (2024) | MRS-YOLO pada *benchmark* sampah multi-objek kondisi ramai; mAP50 74,5%. | Acuan realistis bahwa klaim 98–99% umumnya lahir pada tugas sempit atau laboratorium tertutup; kondisi nyata jauh lebih menantang. |
| Firdaus dkk. (2025) | YOLO11n di Raspberry Pi 5 (NCNN); mAP 98,44%, 8,90 FPS, latensi 110 ms, 2 kelas (plastik vs logam). | Pembanding kelayakan perangkat *edge*; belum mencakup pemisahan polimer maupun kontaminasi visual. |
| Hakim dkk. (2026) | YOLOv8n-cls (HDPE, PET, PP, PS) data Yogyakarta; *retraining* *replay*: F1 data lama 98–99%, data baru 85–88%. | Bukti lokal Indonesia bahwa objek baru menurunkan F1 dan *replay* menjaga performa lama; belum mencakup kontaminasi visual. |
| EcoSort AI (proposal ini) | Dua MobileNetV3-Large (4 kelas jenis + biner kontaminasi visual) + *dashboard Waste Audit* CSV berpetugas. | Berfokus pada keputusan sortir terbantu dan keterlacakan data audit ringan dengan pelaporan keterbatasan domain secara terbuka. |

Untuk pemanfaatan kode terbuka di luar repositori tim (seperti proyek *smart bin* komunitas), tim hanya mengadaptasi pola rancangan setelah memeriksa lisensi tiap repositori. Bobot model keluarga Ultralytics umumnya berlisensi AGPL-3.0, sehingga tidak dibundel ke produk tertutup tanpa skema lisensi yang sesuai. Proyek pihak lain bernama serupa (seperti EcoSortBin) tidak diklaim sebagai karya tim.

## Bab 3. Kelayakan Awal

### 3.1 Kelayakan teknis

Dari empat aspek studi kelayakan panduan program, aspek teknis merupakan satu-satunya bagian yang sudah memiliki bukti kuantitatif awal (Bab 4). Kedua model berbasis MobileNetV3-Large telah dilatih pada CPU tanpa akselerator mahal, dan logika rekomendasi serta *dashboard* web telah melewati uji mandiri. Kebutuhan perangkat keras purwarupa tahap program meliputi satu kamera atau telepon genggam, satu laptop atau komputer mini untuk menjalankan peladen web lokal, rangka dudukan kamera dengan lampu ruangan yang stabil, latar polos tetap, serta wadah pilah berlabel. [PERLU DATA: daftar perangkat yang sudah dimiliki tim, perangkat yang perlu dibeli atau dipinjam, serta pengujian kecepatan inferensi pada perangkat tersebut.]

Tantangan teknis terbesar bukan kecepatan komputasi, melainkan generalisasi lintas domain. Data latih utama kedua model berasal dari kondisi terkontrol Eropa (MMoRWaD), dan uji eksternal menunjukkan penurunan ketepatan yang tajam pada foto kondisi liar maupun sebagian kategori plastik lokal. Strategi peningkatan teknis dirinci pada Bab 7.

### 3.2 Kelayakan pasar dan pengguna

Segmen awal yang disasar adalah pengelola titik pengumpulan kemasan plastik yang sudah memiliki petugas operasional, seperti pengelola kantin kampus, UMKM makanan bervolume harian stabil, atau bank sampah dan fasilitas pemilahan skala kecil. Nilai guna yang ditawarkan berupa konsistensi keputusan sortir antarpetugas dan tersedianya laporan audit komposisi yang biasanya tidak tercatat pada operasional kecil.

[PERLU DATA: hasil wawancara terstruktur terhadap 3–5 calon pengguna atau *problem owner* nyata sesuai panduan program, mencakup alur pemilahan saat ini, kendala terbesar, kesiapan petugas menggunakan kamera, dan kesediaan membayar atau mengikuti uji coba.] Tanpa data wawancara tersebut, tim belum menyatakan adanya validasi pasar maupun permintaan komersial yang terbukti.

### 3.3 Kelayakan finansial

Rumus kelayakan finansial sampai titik impas (*break-even point*, BEP) dan waktu balik modal disusun terbuka pada Bab 6. Kesimpulan layak atau tidaknya secara finansial belum dapat ditarik sebelum harga beli pengepul setempat, massa rata-rata kemasan, volume harian lokasi sasaran, harga satuan perangkat, dan biaya operasional bulanan diperoleh dari sumber nyata.

### 3.4 Regulasi, keselamatan kerja, dan etika data

Operasional pemilahan kemasan plastik bersinggungan dengan aturan pengelolaan sampah setempat serta keselamatan dan kesehatan kerja (K3) petugas. Karena petugas menangani kemasan yang mungkin memuat sisa makanan, minyak, atau cairan basi, prosedur operasional standar wajib mewajibkan alat pelindung diri sederhana (sarung tangan tahan cairan) dan fasilitas cuci tangan setelah sesi pemilahan. [PERLU RUJUKAN: peraturan pengelolaan sampah daerah, ketentuan kampus/pengelola lokasi sasaran, serta aturan bank sampah atau TPS 3R yang berlaku di lokasi uji coba.]

Dari sisi privasi dan etika data, foto masukan stasiun hanya membidik satu kemasan plastik dan tidak ditujukan memuat wajah atau data pribadi. Foto yang diambil di lokasi mitra tetap membutuhkan izin pengelola, dan catatan operasional mitra diperlakukan sebagai data terbatas. Pada sisi dataset publik, tim mematuhi syarat lisensi tiap sumber dan tidak mengunggah ulang foto dataset MMoRWaD ke repositori publik.

## Bab 4. Bukti Konsep dan Tingkat Kesiapan Teknologi

### 4.1 Data latih, pembagian, dan jebakan data (confound)

**A. Data model jenis plastik (Orang 1, Zidan).** Sumber inti berasal dari MMoRWaD (Kalaitzis dkk., 2026) yang dipetakan ke empat kelas: `PET`, `HDPE`, `PP`, dan `non_plastik` (kardus, kertas, baja, aluminium, kaca); kategori komposit, PVC, LDPE, PS, dan *Other* dikeluarkan. Untuk menambah keragaman kelas latih, tiga sumber tambahan hanya dimasukkan ke bagian *train*: Drinking Waste (rencana 300 PET, 300 HDPE botol susu, 150 kaleng aluminium, 150 botol kaca; 8 berkas `.heic` tidak dipakai), TrashNet (600 gambar `non_plastik` berlatar putih), dan PlasticWaste-DB (320 PET, 320 HDPE, 320 PP). Pemeriksaan kebocoran pada 635 item fisik MMoRWaD memastikan nol item muncul di lebih dari satu bagian data. Pada eksekusi pelatihan resmi di *notebook* Zidan, total data tercatat 5.399 gambar: *train* 4.779, *val* 316, dan *test* 304 (*val* dan *test* murni MMoRWaD). *Catatan audit repositori:* pada pembacaan ulang *notebook* setelah sesi uji tambahan, sel Drinking Waste menampilkan `ditambahkan 0` sehingga sel gabungan akhir sempat mencetak 4.499 (*train* 3.879); Zidan perlu menyelaraskan ulang output sel tersebut sebelum arsip final.

Terdapat risiko jalan pintas latar (*background shortcut*) pada data latih model jenis karena TrashNet (600 foto berlatar putih) hanya masuk ke kelas `non_plastik`, sedangkan PlasticWaste-DB hanya masuk ke tiga kelas plastik. Evaluasi internal pada MMoRWaD (latar abu-abu seragam) tidak cukup membuktikan apakah model bergantung pada latar. Selain itu, penyaringan duplikat memakai MD5 hanya menangkap berkas yang identik persis sehingga gambar hasil *resize* atau simpan ulang masih berpeluang lolos.

**B. Data model kontaminasi visual (Orang 2).** MMoRWaD merupakan satu-satunya sumber terbuka berlabel kontaminasi resmi per foto yang dapat diverifikasi saat pengembangan. Seluruh 3.300 sampel dari 721 item fisik dipetakan lengkap (kolom `Contaminates` berawalan `Yes` = terkontaminasi; selain itu = bersih) memakai pembagian resmi `sample_splits.csv` berbasis item fisik sehingga **nol item bocor antar bagian**:

| Bagian data (MMoRWaD Kontaminasi) | Bersih | Terkontaminasi | Total | Porsi Kotor |
| --- | --- | --- | --- | --- |
| *Train* | 1.912 | 671 | 2.583 | 26,0% |
| *Validation* | 272 | 85 | 357 | 23,8% |
| *Test* | 273 | 87 | 360 | 24,2% |
| **Total** | **2.457** | **843** | **3.300** | **25,5%** |

Dua keterbatasan utama pada data kontaminasi dicatat terbuka. Pertama, kelas terkontaminasi bersifat minoritas (843 dari 3.300 sampel) sehingga pelatihan memakai fungsi kerugian berbobot. Kedua, terdapat **jebakan tutup botol (*confound*)**: pada seluruh dataset MMoRWaD, sampel bertutup memiliki label terkontaminasi sebesar **42,7%** (589/1.378), sedangkan sampel tanpa tutup hanya **13,2%** (254/1.922). Karena korelasi kuat ini, ketepatan model kontaminasi wajib dilaporkan terpisah untuk kelompok bertutup dan tanpa tutup.

**Catatan lisensi MMoRWaD:** artikel jurnalnya (Kalaitzis dkk., 2026) berlisensi CC BY. Pada saat pencatatan awal tim, lisensi rekaman dataset Zenodo tidak tercantum dan nomor record versi 2 pada draf (`https://zenodo.org/records/22100809`) berbeda dari DOI pada artikel (`10.5281/zenodo.22226868`). Pengecekan ulang API Zenodo pada 24 Desember 2026 menunjukkan keduanya berasal dari *concept DOI* yang sama (`10.5281/zenodo.18364274`), yakni versi 1 (`22100809`, 25 Agustus 2026) dan versi 2 (`22226868`, 1 September 2026), dengan metadata lisensi API `cc-by-4.0`. Sesuai kebijakan kehati-hatian tim, proposal ini **tidak** mengklaim dataset MMoRWaD berlisensi CC BY dan tidak mengunggah ulang fotonya ke repositori publik sampai tim mengonfirmasi serta menyamakan catatan lisensi antaranggota.

### 4.2 Hasil model jenis plastik (Orang 1, Zidan)

Model jenis dilatih menggunakan MobileNetV3-Large pralatih ImageNet (masukan 224×224, AdamW *lr* 3e-4, *batch* 32, 8 *epoch*, *weighted cross-entropy*, *seed* 42, CPU Colab). Model terbaik dipilih dari *val macro-F1* tertinggi (0,819 di checkpoint Drive). Pada data uji resmi MMoRWaD (n = 304, pembanding tebak kelas mayoritas 0,378), model mencapai **akurasi 0,839** dan ***macro-F1* 0,815** (*weighted-F1* 0,838).

| Kelas (*test* MMoRWaD) | *Precision* | *Recall* | F1 | Jumlah | Prediksi: HDPE / PET / PP / non_plastik |
| --- | --- | --- | --- | --- | --- |
| `HDPE` | 0,830 | 0,746 | 0,786 | 59 | 44 / 3 / 1 / 11 |
| `PET` | 0,914 | 0,835 | 0,873 | 115 | 8 / 96 / 4 / 7 |
| `PP` | 0,767 | 0,719 | 0,742 | 32 | 1 / 2 / 23 / 6 |
| `non_plastik` | 0,793 | 0,939 | 0,860 | 98 | 0 / 4 / 2 / 92 |
| **Rata-rata makro / Total** | **0,826** | **0,810** | **0,815** | **304** | **Akurasi total: 0,839** |

Sumber kesalahan terbesar adalah kemasan plastik yang salah ditebak sebagai `non_plastik` (24 dari 206 sampel plastik: 11 HDPE, 7 PET, 6 PP). Dari 182 sampel plastik yang berhasil dikenali sebagai plastik, sekitar 90% (163/182) tepat jenis resinnya. Penyebab terkonsentrasi pada ***tube* pasta gigi HDPE** (2 objek, 13 sampel: *aim white* dan *colgate*), yang tidak memiliki padanan bentuk pada 86 item HDPE di data latih; 10 dari 13 sampel tersebut salah masuk ke `non_plastik`. Sebagai diagnostik saja, bila item bermerek pasta gigi dikeluarkan (n = 279), akurasi menjadi 0,867 dan *macro-F1* 0,849; angka utama yang dilaporkan tetap 0,839 dan 0,815. Kelas PP memiliki jumlah sampel uji paling kecil (n = 32), sehingga satu kesalahan menggeser *recall* sekitar 3 poin.

Selain MMoRWaD, Orang 1 telah menjalankan dua pengujian tambahan pada data berbeda (tidak masuk pelatihan, disaring memakai *perceptual hash* agar tidak ada gambar mirip *train*):

| Uji Tambahan Orang 1 | Sumber & Ukuran | Hasil Terukur | Catatan & Batasan Utama |
| --- | --- | --- | --- |
| PET & HDPE ban berjalan | Kaggle `mariaqib/hdpe-and-pet-bottle-plastic-waste` (produk harian Indonesia); 600 *crop* (300 HDPE, 300 PET). | Dikenali plastik 0,822; jenis benar semua *crop* 0,783; benar di antara yang dikenali plastik 0,953. PET benar 285/300 (95,0%); HDPE benar 185/300 (61,7%, 96 ditolak ke `non_plastik`). | Domain mirip data latih (foto dari atas, ban berjalan). Label tidak diverifikasi manual dan nomor berkas berurutan membuat jumlah objek unik efektif di bawah 600. |
| Non-plastik vs plastik umum | Roboflow Universe “Mau ke Bandung” (SEC) v4; 600 *crop* (400 `non_plastik`, 200 plastik umum; 32 mirip *train* dibuang). | `non_plastik` benar 0,988 (395/400); plastik dikenali plastik hanya 0,350 (botol 60/100; plastik lain 10/100). Rata-rata kedua sisi 0,669. | Model sangat bias menebak `non_plastik` (87,5% dari seluruh 600 *crop*). Angka 98,8% tidak boleh dikutip sendirian. Lisensi halaman dataset masih [PERLU DATA]. |
| Uji PP lingkungan Indonesia | Rencana folder foto sendiri `foto_sendiri/` di *notebook* Zidan. | **Belum dijalankan** (tanpa output sel). | Bukti PP saat ini hanya bertumpu pada 32 sampel MMoRWaD. |

### 4.3 Hasil model kontaminasi visual (Orang 2)

Dua versi model MobileNetV3-Large pralatih ImageNet (masukan 224×224, normalisasi ImageNet, *seed* 42) dilatih pada CPU dan dibandingkan jujur. **Versi A (*frozen-backbone*)** membekukan seluruh tulang punggung dan hanya melatih kepala *StandardScaler* + *LogisticRegression* (`C=0,001`, `class_weight="balanced"`, ambang keputusan 0,51) yang terpilih dari 81 kandidat pada data validasi; versi ini **bukan *full fine-tuning***. **Versi B (*full fine-tuning*)** melatih seluruh lapisan selama 8 *epoch* (AdamW *lr* 3e-4, *weight decay* 1e-4, *cosine annealing*, *effective batch* 32 via micro-batch 8 × akumulasi gradien 4, bobot kerugian bersih 0,6755 dan terkontaminasi 1,9247, augmentasi *flip* horizontal, rotasi maks 10°, *color jitter* ringan), dipilih dari *val macro-F1* tertinggi pada *epoch* ke-8 (0,6756; val akurasi 0,7675; durasi 185,2 menit).

Sebagai pembanding dasar, menebak kelas mayoritas (`bersih` terus) pada data *test* (n = 360) memberi akurasi 0,758 tetapi *macro-F1* hanya 0,431 dan *recall* kotor 0,000. Karena itu, *macro-F1* dan *recall* terkontaminasi dibaca sebagai angka utama.

| Metrik Uji Internal MMoRWaD (n = 360) | Versi A: *Frozen-backbone* | Versi B: *Full fine-tuning* |
| --- | --- | --- |
| *Val macro-F1* terbaik | 0,705 | 0,6756 (*epoch* 8) |
| *Test macro-F1* | 0,646 | 0,6520 |
| *Test* akurasi (benar / 360) | 0,706 (254/360) | 0,7333 (264/360) |
| Kelas `bersih` — P / R / F1 (n=273) | 0,855 / 0,736 / 0,791 | 0,8391 / 0,8022 / 0,8202 |
| Kelas `terkontaminasi` — P / R / F1 (n=87) | 0,424 / **0,609** / 0,500 | 0,4545 / **0,5172** / 0,4839 |
| *Confusion matrix* [[BB, BK], [KB, KK]] | [[201, 72], [34, 53]] | [[219, 54], [42, 45]] |
| Akurasi bertutup (n=171) | 0,655 (112/171) | 0,6784 (116/171) |
| Akurasi tanpa tutup (n=189) | 0,751 (142/189) | 0,7831 (148/189) |

Perbandingan dua versi ini tidak menghasilkan pemenang mutlak. *Full fine-tuning* menaikkan akurasi uji (+2,7 poin) dan *macro-F1* uji (+0,006), tetapi menurunkan *val macro-F1* serta menurunkan *recall* kelas terkontaminasi dari 0,609 (53/87 tertangkap) menjadi 0,5172 (45/87 tertangkap; 42 kotor lolos). Bila prioritas utama mencegah sampah kotor lolos mencemari aliran daur ulang, versi *frozen-backbone* lebih kuat; bila prioritasnya akurasi total dan beban manual lebih rendah, versi *full fine-tuning* lebih sesuai. Jebakan tutup botol juga tampak konsisten pada kedua model dengan selisih sekitar 9,6–10,5 poin lebih rendah pada kemasan bertutup. Usulan awal sebelum keputusan final adalah *frozen-backbone* dengan ambang 0,70. [PERLU DATA: keputusan tim mengenai versi model kontaminasi dan ambang akhir.]

### 4.4 Hasil pengujian eksternal internet (sudah dijalankan)

Seluruh sumber uji eksternal Orang 2 wajib berbeda dari keempat sumber latih kedua model (MMoRWaD, Drinking Waste, TrashNet, dan PlasticWaste-DB tidak digunakan sebagai data uji). Total 180 citra terkumpul: 100 sampel lintas empat kelas jenis dan 80 *crop* TACO berlabel kontaminasi manual.

**A. Distribusi prediksi kontaminasi pada 100 sampel lintas kelas (25/kelas).** Sumber: PET 25 dari FORTH/RECLAIM (Zenodo DOI `10.5281/zenodo.11065269`, CC BY 4.0, jarak ~51 *frame* dari 1.240 *frame conveyor*), HDPE 25 dari FORTH/RECLAIM (DOI `10.5281/zenodo.11065210`, CC BY 4.0, jarak ~56 *frame* dari 1.362 *frame*), PP 25 dari ScanYourTrash Workshop1 (Basedow dkk., 2026; DOI `10.5281/zenodo.18768641`, CC BY 4.0; catatan kelemahan wajib: mayoritas film fleksibel, hanya 2/25 wadah kaku, dari 15 video sehingga benda unik efektif di bawah 25, label dari kode daur ulang menurut penyusun dataset bukan kode 5 yang terbaca pada foto), dan non-plastik 25 dari *crop* TACO (Proença & Simões, 2020; DOI `10.5281/zenodo.3587843`, CC BY 4.0; anotasi MIT: 9 botol kaca, 8 kaleng minuman, 4 karton bergelombang, 4 karton lain). Dataset Visual Plastic Type Recognition sempat diuji tetapi tidak dipakai karena akses Kaggle menolak tanpa login (404/403) dan salinan cermin GitHub-nya memiliki label rusak hasil *scraping* kata kunci.

Karena 100 sampel ini tidak memiliki label kontaminasi resmi, tabel berikut melaporkan **distribusi prediksi** pada ambang `PERIKSA_MANUAL` 0,70, **bukan akurasi**:

| Kelas (n = 25/kelas) | *Full*: B / T / Manual | *Full*: Rata-rata Yakin | *Frozen*: B / T / Manual | *Frozen*: Rata-rata Yakin |
| --- | --- | --- | --- | --- |
| PET (RECLAIM) | 2 / 6 / 17 | 0,663 | 0 / 23 / 2 | 0,944 |
| HDPE (RECLAIM) | 5 / 2 / 18 | 0,666 | 1 / 18 / 6 | 0,814 |
| PP (ScanYourTrash) | 14 / 0 / 11 | 0,728 | 0 / 21 / 4 | 0,851 |
| Non-plastik (TACO) | 8 / 9 / 8 | 0,751 | 6 / 11 / 8 | 0,787 |
| **Total (100 sampel)** | **29 / 17 / 54** | — | **7 / 73 / 20** | — |

Kesepakatan *argmax* antara kedua model hanya **46 dari 100 sampel**. Versi *frozen* hampir selalu menebak kotor dengan keyakinan tinggi di luar domain, sedangkan versi *full* lebih sering mengarahkan sampel ke `PERIKSA_MANUAL` (54/100). Pola tersebut menjadi sinyal tegas adanya pergeseran domain.

**B. Akurasi kontaminasi pada 80 *crop* TACO berlabel manual (40 bersih / 40 terkontaminasi).** TACO tidak memiliki label kontaminasi resmi, sehingga 80 *crop* dari 77 foto unik dilabeli manual oleh satu penilai memakai definisi terkunci (Bab 2.2). Pada subset botol, proporsi tutup diseimbangkan (bersih 7 bertutup / 4 tanpa tutup; terkontaminasi 7 bertutup / 4 tanpa tutup, plus 1 tidak jelas), tetapi komposisi kategori antar kelas tetap tidak identik (*confound* kategori).

| Model (TACO n = 80; 40/40) | Akurasi (*argmax*) | *Recall* Kotor | *Confusion Matrix* [[BB, BK], [KB, KK]] | Ambang 0,70 (B / T / Manual) |
| --- | --- | --- | --- | --- |
| Versi B (*Full fine-tuning*) | 0,537 (43/80) | 0,375 (15/40) | [[28, 12], [25, 15]] | 30 / 10 / 40 |
| Versi A (*Frozen-backbone*) | 0,562 (45/80) | 0,975 (39/40)* | [[6, 34], [1, 39]] | 1 / 60 / 19 |

**Konteks wajib:* nilai *recall* kotor 0,975 pada versi *frozen* tidak boleh dibaca tanpa konteks bahwa sampel bersih yang benar hanya **6 dari 40** (34 kemasan bersih salah dituduh kotor). Nilai tinggi itu mencerminkan bias prediksi ke arah kotor di domain baru, bukan kemampuan pembeda yang baik. Versi awal uji TACO 44 *crop* (22/22) telah digantikan oleh 80 *crop* ini dan tidak dicampur.

**Kesimpulan domain:** ketepatan model kontaminasi turun dari 73,3% (internal MMoRWaD *full*) ke 53,7–56,2% pada foto luar ruang TACO—nyaris setara tebakan acak. Model masih bergantung kuat pada latar dan gaya foto dataset latih. Kinerja di kantin Indonesia **belum terbukti**; pengujian penentu adalah foto sendiri 40 bersih dan 40 kotor seimbang tutup sesuai protokol yang sudah disiapkan tim (Bab 7). Dataset eksternal lain yang diperiksa: **WaDaBa** (4.000 foto berlabel resin, deformasi, tingkat kotor 0–3, dan tutup) ideal untuk tahap berikut namun menunggu formulir persetujuan dan kata sandi pembuatnya; **SortWaste** dan **CLICK** diperiksa 24 Desember 2026 tetapi tidak diunduh maupun diuji karena lisensi sumber resminya tidak jelas atau saling bertentangan; **KNR – PET –7** (Le Thanh, 2026; DOI `10.17632/5x9bzrk9ch.2`, CC BY 4.0, 5.000+ citra RGB di fasilitas daur ulang Vietnam, arsip 3,27 GB) **terverifikasi pada 24 Desember 2026 tetapi belum diunduh atau diuji** karena berformat deteksi tujuh sub-kelas industri PET (`B1`–`B6`: penyok, lumpur, cairan), bukan label biner residu makanan.

### 4.5 Penilaian Tingkat Kesiapan Teknologi (TKT)

Gagasan EcoSort AI dinilai berada pada rentang TKT 3–4. Klaim yang **aman saat ini adalah TKT 3** (bukti konsep laboratorium terukur pada dua model terpisah). Kenaikan menuju **TKT 4** (komponen terintegrasi tervalidasi di lingkungan laboratorium) mensyaratkan penyambungan bobot model jenis Orang 1 ke *dashboard* dan bukti uji ujung ke ujung untuk 100 sampel eksternal. Target selama program lima bulan adalah mencapai **TKT 5–6** di fasilitas mitra nyata.

## Bab 5. Dampak Ekonomi Sirkular

### 5.1 Rantai dampak dan batas klaim

Rantai dampak yang diharapkan bekerja melalui empat tahap: (1) rekomendasi sortir yang konsisten mengurangi kemasan salah wadah dan kemasan kotor lolos; (2) fraksi bahan terkumpul menjadi lebih seragam menurut polimer dan lebih bersih; (3) bahan bersih lebih mudah diterima pendaur ulang dengan potensi nilai jual lebih baik; dan (4) log audit CSV membantu pengelola melacak sumber kontaminasi utama dari waktu ke waktu. Saat ini tim belum memiliki data dasar (*baseline*) volume maupun tujuan akhir sampah di lokasi sasaran, sehingga proposal ini menyajikan rumus, harga referensi berlokasi-bertanggal, dan faktor emisi bersyarat tanpa mengarang angka total dampak. Mengacu laman resmi Juknis panitia (STP UPN “Veteran” Jawa Timur, 2026), enam bobot penilaian proposal terdiri atas Urgensi dan Relevansi Masalah (20%), Kebaruan dan Kedalaman Teknologi (20%), Potensi Adopsi dan Komersialisasi (20%), Kelayakan dan Kompetensi Tim (15%), Dampak Lingkungan dan Ekonomi (15%), serta Kualitas Proposal dan Rencana Kerja (10%). *Catatan sinkronisasi internal:* catatan kerja awal tim sempat menyebut bobot ekonomi sirkular 35%, sehingga tim tetap perlu mencocokkan versi PDF Buku Panduan terbaru bila ada pembaruan bobot.

### 5.2 Indikator, rumus hitung, dan asumsi terbuka

| Indikator Dampak | Rumus / Cara Pengukuran | Data yang Masih Diperlukan |
| --- | --- | --- |
| Massa terpilah per jenis | Jumlah item per jenis × massa rata-rata per item (kg). | [PERLU DATA: massa rata-rata per jenis dari penimbangan sampel lokal.] |
| Persentase kontaminasi | (Item terkontaminasi ÷ total item teraudit) × 100% per periode. | Tercatat otomatis dari log CSV *dashboard* begitu dipakai. |
| Residu terhindarkan | Massa bahan yang pada kondisi awal terbuang ke TPA tetapi setelah sortir terbantu masuk jalur daur ulang. | [PERLU DATA: *baseline* tujuan akhir sampah lokasi sasaran 3–7 hari.] |
| Nilai ekonomi bahan | Σ (massa bersih terjual per polimer × selisih harga beli lokal bersih vs kotor atau tercampur). | [PERLU DATA: harga beli & syarat kebersihan dari 2–3 pengepul mitra lokal.] |
| Estimasi pengurangan emisi | Σ (massa benar-benar didaur ulang *closed-loop* × faktor emisi per polimer) − emisi listrik sortir & air/energi cuci tambahan. | Faktor emisi acuan EPA WARM (NIST, 2023) di bawah; wajib verifikasi tujuan akhir. |

### 5.3 Harga referensi titik kumpul (bukan harga nasional dan bukan pendapatan EcoSort)

Sebagai acuan awal sebelum survei pengepul lokasi sasaran, tabel berikut memuat harga titik kumpul yang terdokumentasi per kota dan tanggal. Angka ini **bukan** harga seragam nasional dan **bukan** pendapatan EcoSort AI:

| Jenis Bahan & Kondisi | Harga Referensi | Kota / Tanggal Catatan | Catatan Pemakaian |
| --- | --- | --- | --- |
| PET bersih | Rp3.000–4.000/kg | Sumedang & Tangerang, akhir 2026 | Menunjukkan selisih mutu terhadap PET kotor di titik kumpul. |
| PET kotor | Rp2.000/kg | Sumedang & Tangerang, akhir 2026 | Pembanding kondisi belum bersih. |
| PET botol (umum) | Rp2.300/kg | Majalengka, 19 Des 2026 | Variasi harga antardaerah. |
| PP bening / wadah | Rp1.300/kg | Tangerang, akhir 2026 | Acuan awal fraksi PP kaku. |
| Campuran bernilai tinggi | Rp1.200/kg | Padang, Nov 2026 | Skenario konservatif; juga dipakai untuk HDPE rigid bersih sementara sampai survei lokal. |

*Pemisahan rantai nilai:* harga *bale* tingkat hilir (seperti PET *colourless* Rp9.000–9.500/kg dan HDPE *rigid* Rp11.200–12.000/kg) **bukan** pendapatan kantin atau titik pengumpulan kecil. Harga *bale* baru relevan setelah sortir ketat, pemadatan, volume besar, dan akses langsung ke aggregator atau pabrik daur ulang.

### 5.4 Faktor emisi acuan dan syarat closed-loop

Hingga penyusunan proposal ini, tim belum menemukan faktor emisi resmi Indonesia per jenis polimer. Sebagai acuan sementara yang dinyatakan terbuka, dokumentasi model EPA WARM versi 16 (U.S. EPA, 2023) melalui rujukan NIST mencatat estimasi penghematan bersih daur ulang sekitar **1,17 kg CO₂e/kg untuk PET**, **0,86 kg CO₂e/kg untuk HDPE**, dan **1,05 kg CO₂e/kg untuk *mixed plastics***. Penghematan ini hanya sah diklaim apabila plastik benar-benar masuk ke daur ulang *closed-loop* yang menggantikan plastik murni (*virgin*). Kegiatan memilah saja tanpa bukti penjualan dan pengolahan oleh pendaur ulang tidak boleh diklaim penuh sebagai pengurangan emisi. Angka faktor emisi PP dari kerangka berbeda (DESNZ) sengaja **tidak** digabung dalam total karena berkas resminya belum terverifikasi dan kerangka perhitungannya berbeda.

## Bab 6. Model Bisnis dan Hitungan Finansial

### 6.1 Kanvas Model Bisnis (Business Model Canvas)

| Blok BMC | Isian Awal Tim |
| --- | --- |
| Segmen pelanggan | Pengelola titik pengumpulan plastik berpetugas: kantin kampus, UMKM makanan bervolume harian stabil, bank sampah, atau fasilitas pemilahan skala kecil. [PERLU DATA: segmen pertama konkret.] |
| Proposisi nilai | Keputusan sortir jenis + kebersihan visual yang konsisten (termasuk jalur aman `PERIKSA_MANUAL`) serta laporan audit komposisi CSV siap pakai. |
| Saluran | Pemasangan langsung dan pendampingan lapangan skala percontohan oleh tim. [PERLU DATA: saluran akuisisi jangka menengah.] |
| Hubungan pelanggan | Pelatihan singkat petugas, kalibrasi ulang area foto, dan laporan audit berkala. [PERLU DATA: SLA pemeliharaan yang realistis.] |
| Arus pendapatan | [PERLU DATA: pilihan skema akhir—sewa perangkat bulanan, biaya layanan audit, atau penjualan unit sekali beli—beserta dasar harga dari wawancara pengguna.] |
| Sumber daya kunci | Dua model visi komputer, *dashboard Waste Audit*, dudukan kamera & lampu, log audit, serta tim pengembang. |
| Aktivitas kunci | Pengumpulan foto lokal, pelatihan ulang model, instalasi, pelatihan petugas, dan pemeliharaan. |
| Kemitraan kunci | [PERLU DATA: mitra pengolah/pengepul dan *problem owner* nyata. PT Siklus Karya Global (Robries) adalah mitra program, belum mitra tim.] |
| Struktur biaya | Biaya awal perangkat (CapEx) dan biaya operasional bulanan (OpEx), dirinci pada subbab 6.2. |

### 6.2 Struktur biaya (rencana Bulan 1)

Biaya awal (*capital expenditure*) terdiri atas perangkat pengambilan gambar dan komputasi lokal, rangka dudukan kamera serta pencahayaan area foto, wadah pilah berlabel, dan waktu pemasangan serta pelatihan awal petugas. Biaya operasional bulanan mencakup listrik, koneksi internet bila diperlukan untuk cadangan data, pemeliharaan perangkat, pembaruan model dari foto koreksi, dan waktu pendampingan. [PERLU DATA: harga satuan tiap komponen dari katalog atau penjual terverifikasi, dipisahkan antara perangkat yang sudah dimiliki tim dan yang harus dibeli.]

### 6.3 Rumus pendapatan dan titik impas (BEP)

Seluruh angka titik impas dihitung setelah data Bulan 1 terkumpul memakai tiga persamaan berikut:

- **Margin kontribusi per lokasi/bulan** = pendapatan tarif bulanan per lokasi − biaya operasional variabel per lokasi/bulan.
- **Jumlah lokasi titik impas (BEP)** = total biaya tetap bulanan ÷ margin kontribusi per lokasi/bulan.
- **Waktu balik modal per lokasi** = biaya awal per lokasi ÷ margin kontribusi per lokasi/bulan.

Dari sisi pengelola lokasi, tambahan nilai bahan terpilah dihitung dari selisih massa bahan terjual dan selisih harga beli per kilogram sebelum serta sesudah pemakaian stasiun. Setelah data masuk, tim akan menyajikan tiga skenario (pesimistis, dasar, optimistis) dengan perbedaan volume harian, harga beli lokal, dan tarif yang terbuka. Tidak ada angka BEP karangan yang dicantumkan pada proposal ini. [PERLU DATA: tarif/tambahan nilai bahan, biaya variabel, biaya tetap, dan biaya awal per lokasi beserta sumbernya.]

### 6.4 Strategi hilirisasi dan lisensi perangkat lunak

Jalur hilirisasi mengikuti tahapan program: purwarupa teruji di satu lokasi mitra (Bulan 3–4), perbaikan menjadi produk layak minimum (MVP) untuk satu segmen utama, proyek percontohan berbayar atau berskema bagi hasil, lalu opsi lisensi perangkat lunak/stasiun atau kerja sama produksi. Dari sisi lisensi kode, arsitektur inti memakai PyTorch dan MobileNetV3 (lisensi terbuka permisif) serta stdlib Python agar mudah dikemas tanpa ketergantungan pada lisensi *copyleft* ketat seperti AGPL-3.0. [PERLU DATA: keputusan jalur hilirisasi utama dan kebutuhan pendanaan.]

## Bab 7. Rencana Kerja Lima Bulan dan Rencana Bulan 1

### 7.1 Peta jalan program (prinsip validate-before-build)

| Fase Program | Fokus Pekerjaan Tim | Keluaran Terukur |
| --- | --- | --- |
| Bulan 1 — Pendaftaran & fondasi | Pengajuan proposal awal & Surat Pernyataan, konfirmasi silang pedoman UPN, penyambungan bobot Zidan, foto sendiri 40/40, survei pengepul & penimbangan awal. | Tim memenuhi syarat, bukti integrasi TKT 4, data awal lokasi. |
| Bulan 2 — Validasi & model bisnis | Wawancara 3–5 calon pengguna, studi kelayakan empat aspek, penyusunan BMC v1, pemeriksaan regulasi lokal dan konsultasi HKI. | BMC v1 dan minimal satu calon pengguna/*problem owner* tervalidasi. |
| Bulan 3–4 — Purwarupa lapangan | Pelatihan ulang memakai foto lokal, pemasangan stasiun di lokasi mitra, pengukuran akurasi, kontaminasi, dan massa harian bersama mentor. | Purwarupa TKT 5–6 dan BMC v2 berbasis data nyata. |
| Bulan 5 — *Hackathon* final | Penyempurnaan akhir, *pitch deck* tujuh bagian, dokumen siap investasi, dan *business matching* untuk proyek percontohan. | Presentasi final dan tindak lanjut kerja sama. |

### 7.2 Rencana teknis dan validasi Bulan 1 (menaikkan deteksi secara sah)

Langkah di bawah adalah rencana kerja Bulan 1, bukan hasil yang sudah tercapai:

1. **Pengambilan foto sendiri 40 bersih / 40 terkontaminasi seimbang tutup:** dijalankan pada latar dan cahaya stasiun tetap mengikuti berkas `PROTOKOL-FOTO-SENDIRI-40-40.txt` (komposisi per kelas: 16 botol plastik [8 bertutup, 8 tanpa tutup], 8 gelas plastik, 8 wadah makanan plastik, 8 kaleng/karton/stoples; urutan foto acak; verifikasi penilai kedua tanpa melihat prediksi model).
2. **Integrasi bobot model jenis Zidan ke *dashboard*:** memasang `best_jenis.pt` dengan `weights_only=True`, mengganti label `STUB` hanya setelah uji silang cocok, lalu menjalankan uji gabungan dua model pada 100 sampel uji eksternal sebagai bukti menuju TKT 4.
3. **Perluasan data berizin resmi & strategi *replay*:** mengajukan formulir persetujuan dan kata sandi akses **WaDaBa** (*split* wajib per objek fisik), mengevaluasi subset **KNR – PET –7** (Le Thanh, 2026; khusus ketahanan PET penyok/lumpur, bukan pengganti uji residu makanan), serta mengonfirmasi lisensi **SortWaste** kepada penulis sebelum mengunduh. Saat melatih ulang memakai foto lokal, terapkan strategi *replay* sebagaimana diuji Hakim dkk. (2026) agar kinerja pada data awal tidak turun.
4. **Survei 2–3 pengepul atau bank sampah terdekat:** mencatat harga beli aktual (PET bersih vs kotor, HDPE rigid, PP) beserta kota, tanggal, syarat kebersihan, dan volume minimum pengambilan.
5. **Penimbangan volume lokasi 3–7 hari:** mengukur jumlah kemasan per hari, komposisi jenis, massa rata-rata per item, dan porsi terkontaminasi awal sebagai masukan sah rumus dampak dan BEP.

**Risiko utama dan mitigasi:** (a) akurasi tetap rendah di cahaya kantin → gunakan tudung lampu tetap, kumpulkan foto lokal untuk pelatihan ulang, dan pertahankan jalur aman `PERIKSA_MANUAL`; (b) petugas merasa langkah foto terlalu lambat → rancang antarmuka satu klik/kamera langsung dan pilih lokasi dengan petugas jaga tetap; (c) selisih harga bahan tidak menutup biaya → sasar titik bervolume tinggi atau fokus pada nilai audit pengelolaan sampah (*compliance*/laporan keberlanjutan). [PERLU DATA: jadwal rinci per anggota sesuai kalender akademik.]

## Bab 8. Komposisi Tim

Panduan program menyarankan keterwakilan tiga kompetensi: teknis/rekayasa, bisnis/komersial, dan ahli domain limbah atau industri sasaran. Struktur tim saat ini terdiri atas lima mahasiswa; rincian yang belum tersedia ditandai apa adanya:

| Nama | Afiliasi & Prodi | Peran Utama | Kompetensi |
| --- | --- | --- | --- |
| [PERLU DATA: nama ketua] | [PERLU DATA: NIM, prodi, universitas] | [PERLU DATA: peran ketua] | [PERLU DATA] |
| Zidan Fauzan Ikrar | [PERLU DATA: NIM, prodi, universitas] | Orang 1 — model identifikasi jenis plastik & uji tambahan | Teknis |
| Muhammad Arsyad Arroyan | Universitas Negeri Jakarta, Bisnis Digital [PERLU DATA: NIM] | Orang 2 — model kontaminasi visual, uji eksternal, *dashboard Waste Audit*, draf proposal | Teknis & bisnis |
| [PERLU DATA: anggota 4] | [PERLU DATA: NIM, prodi, universitas] | [PERLU DATA] | [PERLU DATA] |
| [PERLU DATA: anggota 5] | [PERLU DATA: NIM, prodi, universitas] | [PERLU DATA] | [PERLU DATA] |

**Status syarat afiliasi UPN & berkas wajib:** berdasarkan laman FAQ resmi panitia (STP UPN “Veteran” Jawa Timur, 2026), *“pendaftaran terbuka bagi peserta dari UPN ‘Veteran’ Jawa Timur maupun institusi lain, tanpa kewajiban memiliki anggota dari UPN ‘Veteran’ Jawa Timur”* dengan ukuran tim 3–6 orang. Namun, catatan awal tim pada Lampiran C/Bab 9 buku pedoman sempat menyebut syarat anggota UPN. [PERLU DATA: cocokkan kembali PDF Buku Panduan resmi dan konfirmasi tertulis ke `hackathonupnvjt2026@gmail.com` sebelum unggah.] Selain itu, template sampul panitia hanya memuat Ketua dan 2 anggota sedangkan tim beranggotakan 5 orang, dan formulir pendaftaran mewajibkan *Surat Pernyataan* resmi serta pengisian peran tiap anggota. [PERLU DATA: konfirmasi perluasan halaman sampul, penanggung jawab ahli domain limbah, serta dosen pembimbing bila ada.]

*Keamanan data pribadi:* kartu identitas (KTM/KTP) kelima anggota untuk berkas PDF gabungan formulir dikumpulkan langsung ke ketua tim, tidak dibagikan di grup terbuka maupun dicantumkan nomornya dalam proposal.

## Bab 9. Penutup

Pemilahan kemasan plastik bekas pakai memerlukan dua pemeriksaan sekaligus: mengenali jenis polimernya dan memastikan tidak ada kontaminasi visual yang menurunkan mutu aliran daur ulang. EcoSort AI menyatukan dua model MobileNetV3-Large dan pencatatan audit berbasis CSV di satu titik pemilahan berpetugas, sehingga keputusan sortir menjadi konsisten dan terukur.

Bukti konsep laboratorium sudah berjalan terukur untuk kedua model beserta kelemahannya—mulai dari *tube* HDPE, bias prediksi `non_plastik` pada data liar, jebakan tutup botol, hingga penurunan akurasi kontaminasi akibat beda domain dari 73,3% menjadi 53,7–56,2%. Posisi aman saat ini adalah TKT 3 dengan *dashboard* kontaminasi nyata dan *stub* jenis. Prioritas berikutnya selama lima bulan program adalah menutup kesenjangan data lapangan: mengintegrasikan bobot model jenis, menjalankan foto sendiri 40/40 seimbang tutup, memvalidasi kebutuhan bersama *problem owner* nyata, dan mengisi hitungan dampak serta BEP dari pengukuran langsung.

## Daftar Pustaka

- Basedow, Lenz, Rau, & Aschenbrenner. (2026). *Participatory Single-Object Waste Dataset from Mobile Citizen-Science Capture (ScanYourTrash Workshop1, video frames)* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.18768641 (CC BY 4.0).
- Febrita, J., Azizah, J. N., Ramadhanis, Z., Anfaresi, S. L. N., & Rahman, H. (2026). Evaluation of Waste Containment and Collection at Dramaga Campus, IPB University. *Jurnal Teknik Sipil dan Lingkungan*, 11(1), 23–32. https://doi.org/10.29244/jsil.11.1.23-32
- Firdaus, A. Z., Lelono, D., & Natan, O. (2025). Sistem Klasifikasi Sampah Otomatis Berbasis Deteksi Objek Real-Time Pada Single Board Computer Dengan Algoritma YOLO. *IJEIS (Indonesian Journal of Electronics and Instrumentation Systems)*, 15(1), 49–60. https://doi.org/10.22146/ijeis.104520
- FORTH / RECLAIM. *RGB images of PET recyclable waste* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.11065269 (CC BY 4.0); dan *RGB images of HDPE recyclable waste* [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.11065210 (CC BY 4.0).
- Hakim, A. R., Taufiq, U., Pratomo, D. N., Syahrian, F., Nugraha, C. F., & Muthahhari, A. (2026). Sistem Pendeteksi Sampah Plastik Menggunakan Algoritma YOLOv8. *Journal of Internet and Software Engineering (JISE)*, 7(1), 9–17. https://journal.ugm.ac.id/v3/JISE/article/view/19504 (DOI: 10.22146/jise.v7i1.19504; catatan: pengalihan doi.org berstatus 404 pada 24 Des 2026).
- Howard, A., Sandler, M., Chu, G., Chen, L.-C., Chen, B., Tan, M., Wang, W., Zhu, Y., Pang, R., Vasudevan, V., Le, Q. V., & Adam, H. (2019). Searching for MobileNetV3. *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)*, 1314–1324. https://doi.org/10.1109/ICCV.2019.00140
- Kalaitzis, E., Tsardoulias, E., & Symeonidis, A. L. (2026). MMoRWaD: A Multimodal Dataset for Recyclable Waste Recognition Acquired with an Edge-Node Reverse Vending Machine Station. *Data*, 11(9), 234. https://doi.org/10.3390/data11090234 (Record Zenodo v1: https://zenodo.org/records/22100809; DOI artikel / v2: 10.5281/zenodo.22226868 — lihat catatan verifikasi lisensi pada Bab 4.1).
- KLH/BPLH. (2025, 22 Juni). *KLH-BPLH Tegaskan Arah Baru Menuju Indonesia Bebas Sampah 2029 dalam Rakornas Pengelolaan Sampah 2025* [Siaran Pers No. SR.123/HUMAS/KLH-BPLH/6/2025]. Kementerian Lingkungan Hidup / Badan Pengendalian Lingkungan Hidup. https://kemenlh.go.id/news/detail/klh-bplh-tegaskan-arah-baru-menuju-indonesia-bebas-sampah-2029-dalam-rakornas-pengelolaan-sampah-2025
- Le Thanh. (2026). *KNR – PET –7: An industrial-grade image dataset of deformed and contaminated PET bottles for fine-grained sorting in emerging markets* (v2) [Dataset]. Mendeley Data. https://doi.org/10.17632/5x9bzrk9ch.2 (CC BY 4.0; terverifikasi 24 Des 2026, belum diunduh atau diuji).
- Miski, A., & Bafail, O. A. (2025). An Advanced CNN-Based Framework for the Automated Detection of Uncovered PET in Recycling Streams. *Polymers*, 17(13), 1736. https://doi.org/10.3390/polym17131736
- Proença, P. F., & Simões, P. (2020). TACO: Trash Annotations in Context for Litter Detection. *arXiv:2003.06975*. Dataset Zenodo: https://doi.org/10.5281/zenodo.3587843 (arsip Zenodo CC BY 4.0; anotasi MIT; cek lisensi per foto sebelum redistribusi publik).
- Ren, Y., Li, Y., & Gao, X. (2024). An MRS-YOLO Model for High-Precision Waste Detection and Classification. *Sensors*, 24(13), 4339. https://doi.org/10.3390/s24134339
- Science and Technology Park UPN “Veteran” Jawa Timur. (2026). *Petunjuk Teknis dan FAQ Sustainable Industry Hack 2026*. https://hackathonupnvjt.id/juknis dan https://hackathonupnvjt.id/faq (diakses 24 Desember 2026).
- Tretsiakova-McNally, S., Lubarsky, H., Vennard, A., Cairns, P., Farrell, C., Joseph, P., Arun, M., Harvey, I., Harrison, J., & Nadjai, A. (2023). Separation and Characterization of Plastic Waste Packaging Contaminated with Food Residues. *Polymers*, 15(13), 2943. https://doi.org/10.3390/polym15132943
- U.S. EPA. (2023, Desember). *Documentation for Greenhouse Gas Emission and Energy Factors Used in the Waste Reduction Model (WARM), Version 16*. U.S. Environmental Protection Agency (nilai PET/HDPE/mixed plastics dirujuk melalui ringkasan NIST 2023). https://www.epa.gov/system/files/documents/2023-12/warm-background_v16_dec.pdf

## Checklist Tim (Terurut dari yang Paling Fatal — Hapus Sebelum Unggah)

- [ ] **1 [TINGGI — CEK SILANG]** Syarat afiliasi UPN “Veteran” Jawa Timur: FAQ situs resmi (24 Des 2026) menyatakan **tidak wajib** memiliki anggota UPN (tim 3–6 orang). Tetap cocokkan dengan PDF Buku Panduan & konfirmasi email ke `hackathonupnvjt2026@gmail.com`.
- [ ] **2 [FATAL]** Template sampul (hanya Ketua + 2 anggota padahal tim 5 orang), *Surat Pernyataan* resmi bertanda tangan, serta batas unggah PDF &le; 5 MB di `app.hackathonupnvjt.id` (tutup 25 Desember 2026).
- [ ] **3 [FATAL]** Identitas lengkap 5 anggota (nama, NIM, prodi, universitas), peran bisnis & ahli domain limbah, serta dosen pembimbing bila ada. (Foto kartu identitas dikirim japri ke ketua, bukan ke grup.)
- [ ] **4 [FATAL]** Lokasi sasaran konkret dan calon *problem owner* nyata (ingat: PT Siklus Karya Global / Robries belum menjadi mitra tim). Konfirmasi juga keselarasan fokus lokasi (kantin/UMKM vs fasilitas pemilahan).
- [ ] **5 [TINGGI]** Wawancara 3–5 calon pengguna nyata & data lapangan lokasi sasaran (volume harian, komposisi awal, proporsi salah pilah).
- [ ] **6 [TINGGI]** Data teknis Orang 1 (Zidan): berkas bobot `best_jenis.pt`, konfirmasi 6 item integrasi, penyelarasan ulang sel Drinking Waste di *notebook*, lisensi halaman Roboflow “Mau ke Bandung”, dan uji PP Indonesia bila sempat.
- [ ] **7 [TINGGI]** Keputusan tim versi model kontaminasi final (*frozen* vs *full*) + ambang `PERIKSA_MANUAL` akhir + bukti uji ujung ke ujung dua model untuk klaim TKT 4.
- [ ] **8 [SEDANG]** Penimbangan massa rata-rata kemasan per jenis plastik (kg/item) selama 3–7 hari di lokasi sasaran.
- [ ] **9 [SEDANG]** Survei harga beli & syarat kebersihan dari 2–3 pengepul/bank sampah terdekat (dengan kota & tanggal).
- [ ] **10 [SEDANG]** Harga satuan perangkat keras & biaya pemasangan/pelatihan dari penjual/katalog (pisahkan milik tim vs beli baru) serta uji kecepatan inferensi.
- [ ] **11 [SEDANG]** Skema pendapatan, biaya operasional tetap/variabel, hitungan BEP & balik modal (skenario pesimistis/dasar/optimistis), dan pilihan jalur hilirisasi.
- [ ] **12 [RENDAH]** Foto sendiri kontaminasi 40 bersih / 40 kotor seimbang tutup (protokol siap), pengajuan izin WaDaBa, konfirmasi lisensi SortWaste ke penulis, peraturan daerah lokasi sasaran, serta tangkapan layar *dashboard* dengan bobot nyata untuk Lampiran C.
