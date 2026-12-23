# EcoSort AI: Pemilahan Kemasan Plastik Berbantuan Kamera dengan Deteksi Jenis dan Kontaminasi Visual

**Proposal Awal Sustainable Industry Hack 2026**
Tema: Sinergi *Deeptech* untuk Mendorong Hilirisasi Inovasi *Waste to Value*

> Catatan draf (hapus sebelum unggah): Draf ini disusun dari bahan nyata tim per 23 Desember 2026. Semua hal yang belum ada datanya ditandai [PERLU DATA: ...] atau [PERLU RUJUKAN: ...] dan dikumpulkan sebagai *checklist* di bagian akhir. Jangan unggah sebelum tanda itu terisi atau dihapus secara sadar oleh tim.
>
> Ketentuan format saat dipindah ke dokumen final: kertas A4, margin 2,5 cm, judul bab Montserrat/Poppins Bold 13, isi Calibri 11 spasi 1,15, isi 10–15 halaman di luar daftar pustaka dan lampiran. [PERLU DATA: konfirmasi ketentuan format ini ke template resmi panitia, karena buku pedoman peserta tidak memuat ketentuan huruf dan margin]

---

## Halaman Sampul

Judul: EcoSort AI: Pemilahan Kemasan Plastik Berbantuan Kamera dengan Deteksi Jenis dan Kontaminasi Visual

Ketua tim: [PERLU DATA: nama ketua, NIM, program studi, universitas]
Anggota 1: [PERLU DATA: nama, NIM, program studi, universitas]
Anggota 2: [PERLU DATA: nama, NIM, program studi, universitas]

[PERLU DATA: template sampul yang diketahui hanya memuat ketua dan 2 anggota, padahal tim beranggotakan 5 orang. Konfirmasi ke panitia apakah sampul boleh diperluas menjadi ketua dan 4 anggota, atau dua anggota lain cukup dicantumkan di bab komposisi tim. Nama kelima anggota beserta afiliasinya belum lengkap di bahan tim]

[PERLU DATA: syarat satu anggota berafiliasi Universitas Pembangunan Nasional "Veteran" Jawa Timur belum terpenuhi. Buku pedoman menyebut syarat afiliasi UPN pada Lampiran C dan Bab 9, tetapi Bab 3.1 membuka peserta dari kampus lain. Konfirmasi bunyi syarat pastinya ke sekretariat, lalu isi nama anggota afiliasi UPN "Veteran" Jawa Timur bila syarat itu berlaku]

Institusi pengusul: [PERLU DATA: nama institusi ketua tim]
Kota, bulan tahun: [PERLU DATA: kota dan bulan pengajuan]

---

## Ringkasan

EcoSort AI adalah stasiun pemilahan berbantuan kamera (*assisted sorting*) untuk kemasan plastik bekas pakai. Pengguna atau petugas meletakkan satu kemasan di depan kamera. Sistem membaca foto itu dengan dua model yang bekerja berurutan. Model pertama mengenali jenis plastik. Model kedua menilai kondisi kebersihannya, bersih atau terkontaminasi secara visual. Gabungan dua hasil itu diterjemahkan menjadi rekomendasi wadah yang sederhana: masuk wadah sesuai jenisnya, cuci dulu, masuk residu, atau periksa manual bila sistem ragu. Petugas tetap yang memasukkan kemasan ke wadah. Sistem tidak menggerakkan aktuator dan tidak menggantikan petugas.

Pemisahan dua model ini disengaja. Kemasan yang jenisnya benar tetapi masih berisi sisa makanan atau noda minyak basah dapat menurunkan mutu bahan yang terkumpul dan menambah pekerjaan pencucian di tahap berikutnya. Sebaliknya, kemasan bersih yang salah wadah mencampuri aliran jenis lain. Satu pertanyaan "plastik apa ini" tidak cukup. Pertanyaan kedua, "layak masuk aliran daur ulang dalam keadaan sekarang atau tidak", sama menentukan.

Kedua model sudah dilatih dan diuji pada data uji terpisah, bukan pada data latih. Model jenis berbasis MobileNetV3-Large mencapai ketepatan uji 0,839 dan *macro-F1* 0,815 pada 304 sampel MMoRWaD, dengan kesulitan terbesar pada kelas *tube* HDPE. Model kontaminasi yang dilatih dari data MMoRWaD yang sama mencapai *macro-F1* validasi 0,705 pada versi *frozen-backbone* dan ketepatan uji 0,7333 pada versi *full fine-tuning*, dengan rincian per kelas dan per kelompok tutup botol dilaporkan apa adanya di Bab 4. Angka-angka ini menempatkan gagasan pada Tingkat Kesiapan Teknologi (TKT) 3–4: bukti konsep bekerja di skala laboratorium, belum teruji di lokasi pemilahan nyata.

Yang belum ada juga ditulis terang di proposal ini. Tim belum memiliki mitra industri atau *problem owner* nyata yang sudah memvalidasi masalah, belum memiliki data timbulan dan komposisi kemasan di lokasi sasaran, dan belum memiliki harga jual bahan, biaya perangkat, serta faktor emisi bersumber untuk hitungan dampak dan keuangan. Bab 5 dan Bab 6 menyusun kerangka hitungannya lengkap dengan rumus dan asumsi yang harus diisi, supaya angka dampak dan titik impas (*break-even point*, BEP) bisa dihitung begitu data lapangan masuk, tanpa mengarang angka di tahap proposal.

Kata kunci: pemilahan plastik, kontaminasi visual, MobileNetV3, *assisted sorting*, ekonomi sirkular, audit sampah

---

## Bab 1. Pernyataan Masalah

### 1.1 Masalah yang dihadapi

Format pernyataan masalah mengikuti panduan program: siapa menghadapi masalah apa, berdampak apa, dan mengapa penting diselesaikan sekarang.

Petugas dan pengelola titik pengumpulan kemasan plastik bekas pakai [PERLU DATA: sebut lokasi sasaran yang konkret, misalnya kantin, bank sampah, atau fasilitas mitra, beserta nama pengelolanya] menghadapi kemasan yang tercampur menurut jenis plastik dan tingkat kebersihannya. Pemilahan masih mengandalkan pengamatan mata dan pengalaman petugas. Kemasan yang tampak sama belum tentu sejenis, dan sisa makanan atau cairan di dalam kemasan sering baru ketahuan setelah terkumpul. Akibatnya sebagian kemasan yang sebenarnya bisa didaur ulang ikut terbuang sebagai residu, sebagian lagi masuk aliran yang salah dan menurunkan mutu bahan terkumpul. [PERLU DATA: bukti lapangan dari lokasi sasaran, misalnya hasil pengamatan atau wawancara petugas, jumlah kemasan per hari, dan perkiraan proporsi yang salah pilah atau terbuang. Tanpa data ini pernyataan masalah masih asumsi tim]

Masalah ini penting diselesaikan sekarang karena program Sustainable Industry Hack 2026 memang diarahkan pada inovasi *waste to value* yang siap diadopsi *problem owner*, dan mitra program di bidang limbah plastik, PT Siklus Karya Global (Robries), tercatat sebagai *problem owner* limbah plastik dan mitra komersial. [PERLU DATA: apakah tim sudah menghubungi mitra program atau calon *problem owner* lain, dan apa tanggapan mereka. Jangan menulis mitra program seolah sudah menjadi mitra tim sebelum ada komunikasi nyata]

### 1.2 Mengapa jenis dan kebersihan harus dibaca bersamaan

Aliran daur ulang kemasan plastik peka pada dua hal sekaligus. Pertama, jenis resin. PET, HDPE, dan PP diolah melalui aliran yang berbeda, sehingga campuran antarjenis menurunkan mutu hasil olahan. Kedua, kebersihan. Sisa makanan, saus, minyak basah, dan cairan yang tertinggal menambah beban pencucian dan dapat membuat satu kelompok bahan ditolak atau dihargai lebih rendah. [PERLU RUJUKAN: sumber yang menyatakan pengaruh kontaminasi terhadap mutu dan harga bahan daur ulang, idealnya dari pelaku daur ulang atau jurnal. Panduan referensi tim mencatat temuan bahwa kontaminasi menurunkan ketepatan model pemilahan jenis secara berarti dan menyarankan tahap deteksi kontaminasi terpisah, tetapi sitasi lengkapnya belum terverifikasi]

Karena itu EcoSort AI tidak berhenti pada pengenalan jenis. Rekomendasi akhir selalu gabungan jenis dan kondisi. Kemasan PET yang bersih diarahkan ke wadah PET. Kemasan yang jenisnya terbaca tetapi terkontaminasi diarahkan untuk dicuci dulu atau, bila kotorannya berat, ke residu. Kemasan yang hasil bacanya ragu diarahkan ke pemeriksaan manual, bukan dipaksa masuk wadah tertentu.

### 1.3 Batas masalah yang diselesaikan

Ruang lingkup tahap awal dibatasi dengan sadar:

1. Satu kemasan dalam satu foto. Sistem belum menangani tumpukan kemasan yang saling menutupi.
2. Jenis plastik yang dikenali mengikuti kelas model jenis yang sudah dilatih. [PERLU DATA: daftar kelas persis model jenis beserta jumlah sampel uji per kelas dari catatan Orang 1]
3. Kontaminasi yang dinilai hanya kontaminasi visual dari foto: sisa makanan atau minuman yang terlihat, noda minyak atau saus yang menempel, dan cairan yang tampak tersisa. Bau, isi botol tertutup, dan kontaminasi kimia tidak terdeteksi.
4. Keluaran sistem berupa rekomendasi wadah dan catatan audit. Pemindahan kemasan ke wadah dilakukan petugas.
5. Lokasi pemakaian awal adalah titik pengumpulan dengan petugas, bukan tempat sampah umum tanpa pengawasan. [PERLU DATA: konfirmasi lokasi dan pola petugas ini dengan calon *problem owner*]

### 1.4 Kanvas pernyataan masalah

| Komponen | Isian tim |
|---|---|
| Apa masalah spesifiknya? | Kemasan plastik bekas pakai tercampur menurut jenis dan kebersihan, pemilahan manual rawan salah wadah dan kemasan kotor lolos ke aliran daur ulang. |
| Siapa yang mengalami masalah ini? | [PERLU DATA: pengelola dan petugas di lokasi sasaran yang konkret] |
| Apa dampaknya bila dibiarkan? | Bahan terkumpul bermutu rendah, sebagian kemasan layak daur ulang terbuang, beban pencucian dan sortir ulang bertambah. [PERLU DATA: besaran dampak di lokasi sasaran] |
| Mengapa penting diselesaikan sekarang? | Tema program mengarah pada hilirisasi *waste to value* dan mitra limbah plastik tersedia di program. [PERLU DATA: alasan waktu dari sisi lokasi sasaran, misalnya target pengurangan residu atau kebutuhan bahan baku] |
| Bukti atau data pendukung yang sudah dimiliki tim | Dua model sudah dilatih dan diuji pada data uji terpisah (Bab 4). Data lapangan lokasi sasaran belum ada. |

---

## Bab 2. Solusi yang Diusulkan

### 2.1 Cara kerja dari sisi pengguna

Alur pemakaian dirancang pendek supaya petugas tidak perlu belajar lama:

1. Petugas meletakkan satu kemasan di area foto yang sudah ditentukan, lalu mengambil foto melalui halaman web EcoSort AI di peramban. Tidak ada aplikasi terpisah yang harus dipasang.
2. Model jenis membaca jenis plastik. Model kontaminasi membaca status bersih atau terkontaminasi beserta skor keyakinannya.
3. Layar menampilkan rekomendasi wadah dengan kata yang tegas: wadah sesuai jenis, CUCI_DULU, RESIDU, atau PERIKSA_MANUAL.
4. Petugas memasukkan kemasan sesuai rekomendasi. Bila rekomendasi tidak sesuai dengan yang petugas lihat, petugas dapat mengoreksinya, dan koreksi itu tercatat.
5. Setiap item tercatat dalam ringkasan sesi: jumlah item, komposisi jenis, persentase terkontaminasi, dan jumlah pemeriksaan manual. Ringkasan dapat diekspor sebagai berkas CSV untuk laporan audit sampah (*waste audit*).

Status PERIKSA_MANUAL muncul bila skor keyakinan model berada di bawah ambang yang ditetapkan dari data validasi. Ambang ini tidak ditetapkan sembarang. Pada model kontaminasi versi *full fine-tuning*, sapuan ambang pada data validasi menunjukkan tukar-menukar yang jelas: ambang 0,70 meloloskan 299 dari 357 sampel dengan ketepatan 0,7960 pada yang lolos dan 16,2% diarahkan ke pemeriksaan manual, sedangkan ambang 0,80 menaikkan ketepatan yang lolos menjadi 0,8214 tetapi pemeriksaan manual naik menjadi 29,4%. [PERLU DATA: ambang akhir yang dipilih tim beserta alasan beban kerja petugas yang bisa diterima di lokasi sasaran]

### 2.2 Arsitektur dua model

Kedua model memakai tulang punggung MobileNetV3-Large yang sudah dilatih awal pada ImageNet, dengan masukan citra 224×224 piksel. Pilihan ini mempertimbangkan ukuran model yang ringan untuk perangkat sederhana di titik pengumpulan. [PERLU DATA: perangkat keras sasaran yang sebenarnya, misalnya laptop, tablet, atau komputer mini di lokasi, beserta hasil uji kecepatan inferensi di perangkat itu]

Model jenis (Orang 1) mengklasifikasikan jenis plastik. Model kontaminasi (Orang 2) mengklasifikasikan dua kelas, BERSIH dan TERKONTAMINASI, dengan definisi label yang dikunci sebelum pelatihan:

- BERSIH: kemasan kosong, tidak ada sisa makanan atau minuman yang terlihat, tidak ada noda minyak basah yang menempel.
- TERKONTAMINASI: ada sisa makanan atau minuman yang terlihat, noda minyak atau saus yang menempel, atau cairan yang tersisa.
- RAGU: sampel yang tidak bisa dipastikan tidak dipaksa masuk kelas dan tidak dipakai melatih.

Keluaran model kontaminasi untuk *dashboard* berbentuk status dan skor keyakinan. *Dashboard* menggabungkannya dengan keluaran model jenis menjadi rekomendasi wadah seperti pada subbab 2.1. [PERLU DATA: status penyambungan kedua model ke *dashboard* saat proposal diajukan, apakah sudah terhubung ujung ke ujung atau masih diuji terpisah. Bahan tim per 20 Desember 2026 mencatat *dashboard* dan penyambungan model sebagai pekerjaan yang direncanakan, jadi jangan mengklaim sudah terhubung sebelum dibuktikan]

### 2.3 *Dashboard* audit sampah

Bagian yang membedakan EcoSort AI dari sekadar alat bantu pilah adalah catatannya. Setiap sesi pemilahan menghasilkan data komposisi: berapa item per jenis, berapa persen terkontaminasi, berapa yang harus diperiksa manual, dan berapa yang dikoreksi petugas. Data ini berguna bagi pengelola untuk melihat sumber kontaminasi terbanyak, menilai apakah sosialisasi ke pengguna membuahkan hasil, dan menyusun laporan ke mitra pengolah. Ekspor CSV membuat data itu bisa diolah lebih lanjut tanpa terkunci di aplikasi. [PERLU DATA: tangkapan layar *dashboard* yang sebenarnya untuk lampiran, bukan gambar rancangan]

### 2.4 Kebaruan dan pembeda

Kebaruan yang diajukan bukan pada arsitektur modelnya. MobileNetV3 adalah arsitektur yang sudah dikenal. Yang diajukan tim adalah gabungan tiga hal pada satu titik pemilahan: pembacaan jenis, pembacaan kontaminasi visual sebagai tahap tersendiri sebelum rekomendasi wadah, dan pencatatan audit per sesi yang bisa diekspor. Pembacaan kontaminasi sebagai tahap tersendiri mengikuti catatan literatur tim bahwa kontaminasi ikut menurunkan ketepatan pemilahan jenis, sehingga kondisi kemasan lebih baik dinilai eksplisit daripada dibiarkan mengganggu model jenis. [PERLU RUJUKAN: sitasi lengkap penelitian deteksi kontaminasi dan pengaruh kontaminasi terhadap ketepatan model jenis. Panduan referensi tim menyebut deteksi kontaminasi botol PET dengan YOLOv8l bermAP@0.5 93% pada publikasi PMC 2025, tetapi judul, penulis, dan tautannya belum terverifikasi untuk dikutip]

[PERLU DATA: perbandingan dengan solusi yang sudah dipakai di lokasi sasaran atau produk sejenis yang beredar, supaya klaim pembeda tidak berdiri sendiri]

---

## Bab 3. Kelayakan Awal

Bab ini mengikuti empat aspek studi kelayakan pada panduan program: teknis, pasar, finansial, dan regulasi. Penilaian jujurnya, aspek teknis sudah punya bukti awal, tiga aspek lain masih menunggu data lapangan.

### 3.1 Teknis

Bukti teknis yang sudah ada dirinci di Bab 4. Ringkasnya, kedua model sudah dilatih dan diuji pada data uji terpisah dengan hasil yang terukur, termasuk kelemahannya. Yang belum terbukti adalah kinerja pada foto yang diambil sendiri di lokasi sasaran, dengan latar, cahaya, dan jenis kemasan setempat. Data latih dan uji saat ini berasal dari MMoRWaD, kemasan Eropa dengan latar dan cahaya terkendali. Perbedaan kondisi itu dapat menurunkan kinerja, dan besar penurunannya belum diketahui. Rencana pengujian eksternal disusun di subbab 4.4.

Kebutuhan teknis untuk purwarupa tahap program: satu kamera atau telepon genggam untuk mengambil foto, satu perangkat untuk menjalankan halaman web dan model, area foto dengan latar tetap, serta wadah pilah berlabel. [PERLU DATA: daftar perangkat yang sudah dimiliki tim dan yang masih harus dibeli atau dipinjam, beserta spesifikasinya]

### 3.2 Pasar dan pengguna

Pengguna awal yang dibayangkan adalah pengelola titik pengumpulan kemasan yang sudah memiliki petugas, misalnya kantin kampus, bank sampah, atau fasilitas mitra pengolah. Nilai yang ditawarkan adalah pemilahan yang lebih konsisten antarpetugas dan catatan komposisi yang selama ini jarang dimiliki pengelola kecil. [PERLU DATA: hasil wawancara 3–5 calon pengguna atau *problem owner* nyata sesuai panduan program, mencakup cara mereka memilah sekarang, kesulitan terbesar, dan kesediaan mencoba purwarupa. Wawancara ini belum tercatat di bahan tim]

Tanpa wawancara itu, tim belum bisa menyatakan ada pihak yang benar-benar membutuhkan dan bersedia membayar. Bab ini sengaja tidak mengisi kekosongan tersebut dengan perkiraan pasar yang mengambang.

### 3.3 Finansial

Kerangka hitungan finansial sampai titik impas disusun di Bab 6. Kesimpulan kelayakan finansial belum bisa ditarik sebelum harga perangkat, biaya operasional, volume kemasan, dan harga bahan terkumpul diketahui dari sumber nyata.

### 3.4 Regulasi dan keselamatan

Pemilahan kemasan plastik bekas pakai bersinggungan dengan ketentuan pengelolaan sampah dan keselamatan kerja petugas. Petugas yang menangani kemasan kotor perlu alat pelindung diri sederhana dan prosedur cuci tangan, sejalan dengan penekanan K3 pada panduan program. [PERLU RUJUKAN: peraturan pengelolaan sampah yang relevan untuk lokasi sasaran, misalnya peraturan daerah setempat dan ketentuan bank sampah atau fasilitas pengolah, beserta kewajiban perizinan bila ada]

Data foto kemasan tidak memuat data pribadi, tetapi foto yang diambil di lokasi mitra tetap perlu izin pengelola, dan data operasional mitra diperlakukan sebagai informasi terbatas sesuai kode etik program.

---

## Bab 4. Bukti Konsep dan Tingkat Kesiapan Teknologi

### 4.1 Data yang dipakai

Model kontaminasi dilatih dari MMoRWaD, dataset kemasan dengan label kontaminasi, sebanyak 3.300 sampel. Label diambil dari kolom kontaminasi pada metadata dataset. Pembagian data dilakukan per item fisik, dan pemeriksaan tim memastikan tidak ada item yang muncul di lebih dari satu bagian data. Rinciannya: data latih 2.583 sampel (1.912 bersih dan 671 terkontaminasi), data validasi 357 sampel (272 bersih dan 85 terkontaminasi), dan data uji 360 sampel (273 bersih dan 87 terkontaminasi). Kelas terkontaminasi adalah minoritas, 843 dari 3.300 sampel, sehingga pelatihan memakai fungsi kerugian berbobot kebalikan frekuensi kelas.

Dua keterbatasan data ini perlu dibaca sejak awal. Pertama, residu pada dataset hanya pengganti terbatas, dan residu cair hanya terdapat pada wadah bertutup. Kedua, label terkontaminasi berkorelasi dengan tutup botol: 42,7% sampel bertutup berlabel terkontaminasi, sedangkan sampel tanpa tutup hanya 13,2%. Model berisiko belajar dari keberadaan tutup, bukan dari kotorannya. Karena risiko itu, ketepatan model dilaporkan terpisah untuk sampel bertutup dan tanpa tutup.

Lisensi dataset juga dicatat apa adanya. Catatan tim menunjukkan lisensi pada rekaman dataset di Zenodo tidak tercantum, sedangkan yang berlisensi CC BY adalah artikel jurnalnya. Tim karena itu tidak mengklaim dataset berlisensi CC BY dan tidak mengunggah ulang foto dataset ke repositori publik. [PERLU RUJUKAN: sitasi resmi MMoRWaD beserta DOI dataset dan artikelnya, diambil dari halaman rekamannya]

Model jenis dilatih Orang 1 dengan data yang mencakup MMoRWaD dan sumber lain. [PERLU DATA: rincian sumber data latih model jenis, jumlah sampel per kelas, dan cara pembagian datanya dari catatan Orang 1. Bahan analisis tim menyebut sumber latih model jenis meliputi MMoRWaD, Drinking Waste, TrashNet, dan PlasticWaste-DB, tetapi rincian jumlah dan pembagiannya belum ada di bahan yang dibaca untuk draf ini]

### 4.2 Hasil model jenis

Model jenis berbasis MobileNetV3-Large mencapai ketepatan 0,839 dan *macro-F1* 0,815 pada data uji 304 sampel MMoRWaD. Kesulitan terbesar tercatat pada kelas *tube* HDPE, yang menjadi leher botol kinerja model ini. [PERLU DATA: matriks kebingungan dan nilai *precision*, *recall*, serta F1 per kelas model jenis, supaya kelas yang lemah terlihat dan rencana perbaikannya bisa ditulis spesifik]

Angka ini dibaca sebagai bukti konsep, bukan janji kinerja lapangan. Data uji berasal dari sumber yang sama dengan sebagian data latih dan kondisinya terkendali.

### 4.3 Hasil model kontaminasi

Dua versi model kontaminasi sudah dilatih dengan pola yang sama, MobileNetV3-Large pralatih ImageNet, masukan 224×224, augmentasi *flip* horizontal, rotasi acak, dan *color jitter* ringan pada data latih, pengoptimal AdamW dengan laju belajar 3e-4, 8 *epoch*, dan model terbaik dipilih dari *macro-F1* validasi tertinggi sebelum data uji dievaluasi satu kali.

Versi pertama memakai *frozen backbone*, hanya kepala klasifikasi yang dilatih. Hasilnya *macro-F1* validasi 0,705, ketepatan uji 0,706, dan *recall* kelas terkontaminasi 0,609.

Versi kedua memakai *full fine-tuning*, seluruh lapisan dilatih. Model terbaiknya berasal dari *epoch* ke-8 dengan *macro-F1* validasi 0,6756. Pada data uji 360 sampel, ketepatannya 0,7333 (264 dari 360 benar) dan *macro-F1* 0,6520. Rincian per kelasnya: kelas bersih ber-*precision* 0,8391 dan *recall* 0,8022 dari 273 sampel, kelas terkontaminasi ber-*precision* 0,4545 dan *recall* 0,5172 dari 87 sampel. Matriks kebingungannya menunjukkan 219 kemasan bersih terbaca benar dan 54 terbaca terkontaminasi, sedangkan 45 kemasan terkontaminasi terbaca benar dan 42 lolos terbaca bersih.

Perbandingan dua versi ini tidak menghasilkan pemenang yang bersih. *Full fine-tuning* menaikkan ketepatan uji dari 0,706 menjadi 0,7333, tetapi *recall* kelas terkontaminasi justru turun dari 0,609 menjadi 0,5172. Artinya versi kedua lebih sering benar secara keseluruhan, tetapi lebih banyak kemasan kotor yang lolos. Untuk keperluan pemilahan, kemasan kotor yang lolos adalah kesalahan yang lebih mahal, karena mencemari aliran bahan. Pemilihan versi yang dipakai di purwarupa karena itu tidak cukup didasarkan pada ketepatan total. [PERLU DATA: keputusan tim mengenai versi model kontaminasi yang dipakai, beserta pertimbangan tukar-menukar antara ketepatan total dan *recall* kelas terkontaminasi]

Jebakan tutup botol juga terbukti pada hasil uji versi *full fine-tuning*. Ketepatan pada sampel bertutup hanya 0,6784 (116 dari 171), sedangkan sampel tanpa tutup mencapai 0,7831 (148 dari 189). Selisih ini sejalan dengan korelasi label dan tutup pada data latih, dan menjadi alasan tim merencanakan data uji lapangan dengan proporsi tutup yang seimbang antara kelas bersih dan terkontaminasi.

### 4.4 Rencana pengujian eksternal

Pengujian berikutnya harus memakai foto dari sumber yang berbeda dari semua sumber data latih kedua model, supaya tidak terjadi kebocoran data. Analisis tim per 23 Desember 2026 menyimpulkan pilihan yang sah sebagai berikut. Untuk model jenis, foto PET dan HDPE dapat diambil dari dataset FORTH/RECLAIM, foto *conveyor belt* fasilitas daur ulang berlisensi CC BY 4.0, dengan pengambilan sampel berjarak agar benda yang sama tidak terhitung berkali-kali dari bingkai berurutan. Foto PP dapat diambil dari folder PP dataset Visual Plastic Type Recognition setelah seleksi manual membuang foto katalog berlatar putih, dengan catatan labelnya berasal dari penyusun dataset, bukan dari kode resin yang terbaca. Sampel nonplastik dapat diambil dari TACO, foto sampah luar ruang berkategori benda seperti botol kaca, kaleng, dan karton. Rencana jumlahnya 25 sampel per kelas.

Untuk model kontaminasi, analisis yang sama menyimpulkan belum ada sumber internet bersih lawan kotor yang sah dan terverifikasi. Pengujian eksternalnya tetap foto sendiri, direncanakan 40 kemasan bersih dan 40 kemasan terkontaminasi dengan proporsi tutup yang seimbang. Dataset WaDaBa, yang mengodekan jenis resin dan tingkat kekotoran, dinilai paling ideal untuk tahap berikutnya, tetapi aksesnya memerlukan formulir persetujuan dan kata sandi dari pembuatnya. [PERLU DATA: status pengiriman formulir akses WaDaBa dan hasil pengujian eksternal bila sudah dijalankan sebelum pengajuan]

Kelemahan pengujian eksternal multi-sumber juga dicatat: empat kelas berasal dari tiga sumber berbeda dengan latar khas masing-masing, sehingga model bisa terbantu ciri latar. Hasilnya nanti dibaca dengan keterbatasan itu, dan foto sendiri di lokasi sasaran tetap menjadi pengujian yang paling kuat.

### 4.5 Penilaian TKT

Berdasarkan bukti di atas, tim menilai EcoSort AI berada pada TKT 3–4. Bukti konsep kedua model sudah diuji di skala laboratorium pada data uji terpisah, sesuai pengertian TKT 3 pada panduan program. Penilaian menuju TKT 4, komponen tervalidasi dalam lingkungan laboratorium, bergantung pada penyambungan kedua model dan *dashboard* menjadi satu alur yang teruji ujung ke ujung. [PERLU DATA: bukti uji ujung ke ujung, misalnya rekaman atau catatan uji foto masuk sampai rekomendasi wadah dan ekspor CSV, untuk menguatkan klaim TKT 4. Tanpa bukti itu klaim yang aman adalah TKT 3]

Target selama program adalah menaikkan purwarupa ke TKT 5–6, teruji pada lingkungan yang mendekati kondisi nyata di fasilitas mitra, mengikuti lintasan program pada Bulan 3–4.

---

## Bab 5. Dampak Ekonomi Sirkular

Penilaian program memberi bobot 35% pada dampak ekonomi sirkular. Bab ini menyusun cara dampak EcoSort AI dihitung, lengkap dengan asumsi yang harus diisi dari data nyata. Angka dampak akhir belum ditulis karena data dasarnya belum dimiliki tim. Mengisi angka dampak dari perkiraan tanpa sumber akan menyesatkan penilai dan tim sendiri.

### 5.1 Rantai dampak

Dampak yang diharapkan berjalan melalui rantai berikut. Rekomendasi wadah yang konsisten mengurangi kemasan salah aliran dan kemasan kotor yang lolos. Bahan terkumpul menjadi lebih seragam menurut jenis dan lebih bersih. Bahan yang lebih seragam dan bersih lebih mudah diterima pengolah dan berpotensi dihargai lebih baik. Kemasan yang sebelumnya terbuang sebagai residu karena ragu atau tercampur dapat masuk aliran daur ulang. Catatan audit per sesi membantu pengelola menekan sumber kontaminasi dari waktu ke waktu.

Setiap mata rantai itu perlu bukti sendiri. Tim belum memiliki data awal (*baseline*) di lokasi sasaran, sehingga belum bisa menyatakan berapa besar perbaikan yang akan terjadi.

### 5.2 Indikator dan rumus hitung

Indikator yang akan dilaporkan selama program:

1. Jumlah dan massa kemasan yang terpilah per jenis per periode. Massa dihitung dari jumlah item dikali massa rata-rata per item untuk tiap jenis. [PERLU DATA: massa rata-rata kemasan per jenis dari penimbangan sampel di lokasi sasaran]
2. Persentase terkontaminasi dari seluruh kemasan yang masuk, dan perubahan persentase itu antarperiode.
3. Persentase kemasan yang masuk aliran daur ulang dibandingkan keadaan awal sebelum EcoSort AI dipakai. [PERLU DATA: data awal komposisi dan tujuan akhir kemasan di lokasi sasaran]
4. Massa residu yang terhindarkan, yaitu massa kemasan yang pada keadaan awal terbuang tetapi setelah pemilahan berbantuan masuk aliran daur ulang.
5. Perkiraan pengurangan emisi, dihitung dari massa bahan yang terdaur ulang dikali faktor emisi yang sesuai untuk tiap jenis plastik, dikurangi emisi dari kegiatan pemilahan dan pencucian tambahan. [PERLU RUJUKAN: faktor emisi daur ulang per jenis plastik dari sumber yang bisa dipertanggungjawabkan, beserta batas sistem perhitungannya. Faktor emisi tidak boleh diambil dari ingatan atau perkiraan tim]
6. Nilai ekonomi bahan terkumpul, dihitung dari massa per jenis dikali harga beli pengolah untuk bahan dengan tingkat kebersihan yang dicapai. [PERLU DATA: harga beli per kilogram per jenis dan syarat kebersihan dari pengolah atau pengepul yang nyata]

### 5.3 Asumsi yang wajib dinyatakan

Setiap angka dampak yang nanti dilaporkan wajib disertai asumsinya: volume kemasan per hari dan hari operasi per bulan di lokasi, proporsi tiap jenis, massa rata-rata per item, tingkat ketepatan rekomendasi yang terukur di lapangan, proporsi rekomendasi yang diikuti petugas, dan tujuan akhir tiap aliran bahan. Asumsi yang berubah harus mengubah angka dampaknya secara terbuka, bukan disembunyikan.

---

## Bab 6. Model Bisnis dan Hitungan Finansial

### 6.1 Kanvas model bisnis

Kanvas berikut mengikuti sembilan blok *Business Model Canvas* pada panduan program. Isian yang belum terverifikasi ditandai apa adanya.

| Blok | Isian awal tim |
|---|---|
| Segmen pelanggan | Pengelola titik pengumpulan kemasan plastik yang memiliki petugas pilah. [PERLU DATA: segmen pertama yang konkret beserta nama calon penggunanya] |
| Proposisi nilai | Pemilahan jenis dan kebersihan yang konsisten antarpetugas, rekomendasi wadah yang tegas termasuk status periksa manual, dan catatan audit komposisi yang bisa diekspor. |
| Saluran | Pemasangan langsung di lokasi pengguna dan pendampingan awal oleh tim. [PERLU DATA: saluran penjualan atau kemitraan yang realistis untuk tim mahasiswa] |
| Hubungan pelanggan | Pendampingan pemakaian, pelatihan petugas, dan laporan audit berkala. [PERLU DATA: bentuk layanan purnajual yang sanggup dijalankan tim] |
| Arus pendapatan | [PERLU DATA: skema pendapatan yang dipilih, misalnya penjualan perangkat, sewa bulanan, atau biaya layanan per lokasi, beserta dasar harganya. Belum ada calon pengguna yang menyatakan kesediaan membayar] |
| Sumber daya kunci | Dua model klasifikasi, *dashboard* web, area foto dan perangkat di lokasi, data audit, serta tim pengembang. |
| Aktivitas kunci | Pengembangan dan pengujian model, pemasangan dan pelatihan di lokasi, pemeliharaan, dan penyusunan laporan audit. |
| Kemitraan kunci | [PERLU DATA: mitra industri atau *problem owner* nyata. Mitra program yang relevan dengan limbah plastik adalah PT Siklus Karya Global (Robries), tetapi hubungan tim dengan mitra tersebut belum terjalin] |
| Struktur biaya | Perangkat, pengembangan, pemasangan, pelatihan, pemeliharaan, dan operasional bulanan. Rinciannya di subbab 6.2. |

### 6.2 Struktur biaya

Biaya awal (*capital expenditure*) meliputi perangkat pengambilan foto dan komputasi, dudukan kamera dan pencahayaan area foto, wadah pilah berlabel, serta biaya pemasangan dan pelatihan awal. Biaya operasional bulanan meliputi listrik, koneksi internet bila diperlukan, pemeliharaan perangkat, pembaruan model, dan waktu pendampingan.

[PERLU DATA: harga satuan tiap komponen dari penjual atau katalog yang bisa ditunjukkan, bukan perkiraan. Pisahkan komponen yang sudah dimiliki tim dari yang harus dibeli]

### 6.3 Pendapatan dan titik impas

Pendapatan per lokasi per bulan bergantung pada skema yang dipilih. Bila skemanya sewa atau biaya layanan, pendapatan adalah tarif bulanan per lokasi. Bila pengelola memperoleh tambahan nilai dari bahan terkumpul yang lebih bersih dan lebih banyak, tambahan nilai itu dihitung dari selisih massa bahan yang terjual dan selisih harga per kilogram sebelum dan sesudah pemakaian, sesuai rumus di subbab 5.2.

Titik impas dihitung dengan rumus berikut:

- Margin kontribusi per lokasi per bulan = pendapatan per lokasi per bulan − biaya operasional variabel per lokasi per bulan.
- Jumlah lokasi titik impas = total biaya tetap per bulan ÷ margin kontribusi per lokasi per bulan.
- Waktu balik modal per lokasi = biaya awal per lokasi ÷ margin kontribusi per lokasi per bulan.

[PERLU DATA: seluruh masukan rumus di atas, yaitu tarif atau tambahan nilai bahan, biaya operasional variabel, biaya tetap, dan biaya awal per lokasi, masing-masing dengan sumbernya. Setelah terisi, hitung BEP dalam jumlah lokasi dan waktu balik modal, lalu uji kepekaannya terhadap volume kemasan dan harga bahan]

Skenario yang akan disajikan setelah data masuk adalah skenario pesimistis, dasar, dan optimistis, dengan perbedaan asumsi volume, harga bahan, dan tarif yang dinyatakan terbuka. Tim tidak menyajikan angka BEP pada draf ini karena masukannya belum ada.

### 6.4 Strategi hilirisasi

Lintasan yang direncanakan mengikuti panduan program: purwarupa teruji di lokasi mitra selama program, lalu *minimum viable product* untuk satu segmen pengguna pertama, proyek percontohan bersama mitra, dan setelah itu pilihan lisensi, produksi bersama, atau perusahaan rintisan (*spin-off*). [PERLU DATA: pilihan jalur hilirisasi yang paling masuk akal bagi tim beserta alasan dan kebutuhan pendanaannya]

---

## Bab 7. Rencana Kerja Selama Program

Rencana ini mengikuti lima fase program dan prinsip *validate-before-build*, memvalidasi masalah sebelum membangun lebih jauh.

| Fase | Pekerjaan tim | Keluaran |
|---|---|---|
| Bulan 1, pendaftaran dan seleksi | Mengajukan proposal ini, melengkapi komposisi tim dan syarat afiliasi, menghubungi calon *problem owner*. | Proposal awal dan tim yang memenuhi syarat. |
| Bulan 2, validasi dan model bisnis | Wawancara 3–5 calon pengguna, studi kelayakan empat aspek, penyusunan BMC versi 1, pemeriksaan regulasi dan legalitas dasar, konsultasi kekayaan intelektual ke Sentra HKI bila ada unsur kebaruan. | BMC versi 1 dan solusi tervalidasi ke minimal satu calon pengguna nyata. |
| Bulan 3–4, pengembangan purwarupa | Menyambungkan kedua model ke *dashboard*, pengujian eksternal dan foto lapangan, pemasangan purwarupa di lokasi mitra, pengukuran dampak dan ketepatan di lapangan bersama mentor teknis dan mentor bisnis-hilirisasi. | Purwarupa TKT 5–6 dan BMC versi 2. |
| Bulan 5, hackathon | Penyempurnaan akhir, *pitch deck* final tujuh bagian, dokumen siap investasi, dan *business matching* untuk peluang proyek percontohan. | Presentasi final dan peluang kerja sama. |

[PERLU DATA: jadwal rinci per anggota dan pembagian tanggung jawab tiap fase, disesuaikan dengan kalender akademik tim]

Risiko utama yang diantisipasi: kinerja model turun pada foto lapangan, calon pengguna tidak bersedia mengubah cara kerja petugas, dan harga bahan terkumpul tidak cukup menutup biaya operasional. Penanganannya berturut-turut adalah pengumpulan foto lapangan untuk pelatihan ulang, perancangan alur yang tidak menambah langkah petugas, dan pemilihan segmen pengguna dengan volume kemasan yang cukup besar. [PERLU DATA: penilaian risiko ini setelah wawancara calon pengguna dan uji lapangan]

---

## Bab 8. Komposisi Tim

Panduan program menyarankan tiga kompetensi terwakili dalam tim: teknis atau rekayasa, bisnis atau komersial, dan ahli domain yang memahami karakter limbah atau industri sasaran.

| Nama | Afiliasi | Peran | Kompetensi |
|---|---|---|---|
| [PERLU DATA: nama ketua] | [PERLU DATA] | [PERLU DATA] | [PERLU DATA] |
| Zidan [PERLU DATA: nama lengkap] | [PERLU DATA] | Orang 1, model identifikasi jenis plastik | Teknis |
| Muhammad Arsyad Arroyan | Universitas Negeri Jakarta, Bisnis Digital [PERLU DATA: konfirmasi pencantuman NIM dan program studi] | Orang 2, model kontaminasi visual dan *dashboard* audit sampah | Teknis dan bisnis |
| [PERLU DATA: nama anggota keempat] | [PERLU DATA] | [PERLU DATA] | [PERLU DATA] |
| [PERLU DATA: nama anggota kelima] | [PERLU DATA] | [PERLU DATA] | [PERLU DATA] |

[PERLU DATA: anggota berafiliasi UPN "Veteran" Jawa Timur belum ada. Syarat ini harus dipenuhi atau dikonfirmasi pengecualiannya ke panitia sebelum pengajuan, karena Lampiran C pedoman mencantumkan syarat afiliasi dan komposisi kompetensi sebagai syarat keluar Bulan 1]

[PERLU DATA: siapa yang memegang peran bisnis atau komersial dan siapa ahli domain limbah dalam tim. Dua peran ini belum terlihat dari bahan yang ada, padahal keduanya dinilai pada seleksi awal]

[PERLU DATA: dosen pembimbing bila ada, beserta afiliasinya]

---

## Bab 9. Penutup

Intinya, persoalan pemilahan kemasan plastik bukan hanya soal mengenali jenis plastiknya, melainkan juga menilai apakah kemasan itu layak masuk aliran daur ulang dalam keadaan sekarang. EcoSort AI menjawab dua pertanyaan itu sekaligus di satu titik pemilahan, lalu mencatat hasilnya sebagai data audit yang bisa dipakai pengelola. Kedua modelnya sudah punya bukti konsep terukur di skala laboratorium, lengkap dengan kelemahan yang dilaporkan apa adanya, terutama *recall* kelas terkontaminasi dan selisih ketepatan pada kemasan bertutup.

Pekerjaan terpenting berikutnya bukan menambah fitur, melainkan memvalidasi masalah ke *problem owner* nyata, menguji purwarupa pada foto dan lokasi sebenarnya, dan mengisi hitungan dampak serta keuangan dari data lapangan. Program lima bulan ini memberi lintasan yang pas untuk pekerjaan itu, dari validasi dan model bisnis menuju purwarupa TKT 5–6 dan *business matching*.

---

## Daftar Pustaka

[PERLU RUJUKAN: sitasi MMoRWaD, dataset dan artikel jurnalnya, beserta DOI]
[PERLU RUJUKAN: sitasi MobileNetV3 dan pralatih ImageNet yang dipakai kedua model]
[PERLU RUJUKAN: penelitian deteksi kontaminasi kemasan plastik dan pengaruh kontaminasi terhadap ketepatan model pemilahan jenis, diverifikasi judul, penulis, tahun, dan tautannya]
[PERLU RUJUKAN: dataset pengujian eksternal yang direncanakan, FORTH/RECLAIM, Visual Plastic Type Recognition, TACO, dan WaDaBa, beserta lisensi masing-masing]
[PERLU RUJUKAN: sumber data timbulan dan daur ulang plastik Indonesia yang dipakai pada latar belakang]
[PERLU RUJUKAN: faktor emisi daur ulang per jenis plastik untuk Bab 5]
[PERLU RUJUKAN: peraturan pengelolaan sampah yang relevan untuk lokasi sasaran]

---

## Lampiran

### Lampiran A. Rincian hasil model kontaminasi

Data MMoRWaD 3.300 sampel, terbagi latih 2.583, validasi 357, dan uji 360 per item fisik tanpa kebocoran antar-bagian. Versi *frozen backbone*: *macro-F1* validasi 0,705, ketepatan uji 0,706, *recall* terkontaminasi 0,609. Versi *full fine-tuning*: *macro-F1* validasi terbaik 0,6756 pada *epoch* ke-8, ketepatan uji 0,7333, *macro-F1* uji 0,6520, *precision* terkontaminasi 0,4545, *recall* terkontaminasi 0,5172. Ketepatan uji sampel bertutup 0,6784 dan tanpa tutup 0,7831. Sapuan ambang PERIKSA_MANUAL pada data validasi dirinci di subbab 2.1.

[PERLU DATA: tangkapan layar atau tabel keluaran pelatihan kedua model sebagai bukti lampiran]

### Lampiran B. Rincian hasil model jenis

Ketepatan uji 0,839 dan *macro-F1* 0,815 pada 304 sampel MMoRWaD, dengan kelas *tube* HDPE sebagai kesulitan terbesar. [PERLU DATA: rincian per kelas dan matriks kebingungan dari Orang 1]

### Lampiran C. Tampilan *dashboard*

[PERLU DATA: tangkapan layar *dashboard* sebenarnya, halaman sortir, ringkasan sesi, dan contoh ekspor CSV]

---

## Checklist Tim: Semua [PERLU DATA] dan [PERLU RUJUKAN] (hapus sebelum unggah)

### Syarat dan administrasi

1. [ ] Konfirmasi ketentuan format dokumen final ke template resmi panitia: A4, margin 2,5 cm, judul bab Montserrat/Poppins Bold 13, isi Calibri 11 spasi 1,15, isi 10–15 halaman di luar daftar pustaka dan lampiran.
2. [ ] Konfirmasi sampul ketua dan 2 anggota padahal tim 5 orang: boleh diperluas atau anggota lain cukup di Bab 8.
3. [ ] Penuhi atau konfirmasi syarat satu anggota berafiliasi UPN "Veteran" Jawa Timur. Saat ini belum terpenuhi.
4. [ ] Nama lengkap, NIM, program studi, dan universitas kelima anggota, ketua tim, institusi pengusul, kota dan bulan pengajuan.
5. [ ] Pemegang peran bisnis atau komersial dan ahli domain limbah, serta dosen pembimbing bila ada.
6. [ ] Jadwal rinci per anggota selama lima bulan program.

### Masalah dan mitra

7. [ ] Lokasi sasaran konkret dan nama pengelolanya.
8. [ ] Data lapangan lokasi sasaran: jumlah kemasan per hari, komposisi jenis, proporsi salah pilah atau terbuang, dan tujuan akhir kemasan saat ini.
9. [ ] Wawancara 3–5 calon pengguna atau *problem owner* nyata beserta catatannya.
10. [ ] Mitra industri atau *problem owner* yang benar-benar sudah dihubungi dan tanggapannya. Mitra program PT Siklus Karya Global (Robries) belum menjadi mitra tim.
11. [ ] Alasan waktu dari sisi lokasi sasaran dan perbandingan dengan cara atau produk pemilahan yang sudah ada.

### Teknis

12. [ ] Daftar kelas persis model jenis, jumlah sampel per kelas, sumber data latih, dan cara pembagian datanya.
13. [ ] Matriks kebingungan serta *precision*, *recall*, dan F1 per kelas model jenis.
14. [ ] Status penyambungan kedua model ke *dashboard* dan bukti uji ujung ke ujung untuk klaim TKT 4.
15. [ ] Keputusan versi model kontaminasi yang dipakai, *frozen backbone* atau *full fine-tuning*, dengan pertimbangan *recall* kelas terkontaminasi.
16. [ ] Ambang PERIKSA_MANUAL akhir dan beban pemeriksaan manual yang diterima petugas.
17. [ ] Perangkat keras sasaran, daftar perangkat yang dimiliki dan yang harus dibeli, serta hasil uji kecepatan inferensi.
18. [ ] Hasil pengujian eksternal model jenis dan foto sendiri model kontaminasi 40 bersih dan 40 terkontaminasi seimbang tutup, bila sudah dijalankan.
19. [ ] Status formulir akses dataset WaDaBa.
20. [ ] Tangkapan layar *dashboard* sebenarnya dan contoh ekspor CSV.

### Dampak dan finansial

21. [ ] Massa rata-rata kemasan per jenis dari penimbangan sampel.
22. [ ] Data awal komposisi dan tujuan akhir kemasan di lokasi sasaran untuk menghitung residu terhindarkan.
23. [ ] Harga beli bahan per kilogram per jenis dan syarat kebersihan dari pengolah atau pengepul nyata.
24. [ ] Harga satuan perangkat dan biaya pemasangan serta pelatihan dari penjual atau katalog.
25. [ ] Biaya operasional bulanan, biaya tetap, dan skema pendapatan beserta dasar tarifnya.
26. [ ] Hitungan BEP jumlah lokasi dan waktu balik modal dari masukan nyata, beserta skenario pesimistis, dasar, dan optimistis.
27. [ ] Pilihan jalur hilirisasi dan kebutuhan pendanaannya.

### Rujukan

28. [ ] Sitasi dan DOI MMoRWaD, dataset dan artikelnya. Jangan mengklaim dataset berlisensi CC BY.
29. [ ] Sitasi MobileNetV3 dan ImageNet.
30. [ ] Sitasi terverifikasi penelitian deteksi kontaminasi dan pengaruh kontaminasi terhadap ketepatan model jenis.
31. [ ] Sitasi dan lisensi dataset uji eksternal: FORTH/RECLAIM, Visual Plastic Type Recognition, TACO, WaDaBa.
32. [ ] Sumber data timbulan dan daur ulang plastik Indonesia.
33. [ ] Faktor emisi daur ulang per jenis plastik beserta batas sistemnya.
34. [ ] Peraturan pengelolaan sampah yang relevan untuk lokasi sasaran.
35. [ ] Sumber pengaruh kontaminasi terhadap mutu dan harga bahan daur ulang.
