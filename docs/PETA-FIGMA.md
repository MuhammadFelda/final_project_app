# Peta Figma

Sumber: [Dashboard Kinerja Publikasi & HKI PENS](https://www.figma.com/design/u86JKtuPjbcN6ap1B4apJM/Dashboard-Kinerja-Publikasi---HKI-PENS). Lebar acuannya 1440 px. File ada di `src/final_project_app/`.

| Layar                         | Alamat                                   | File                                        |
| ----------------------------- | ---------------------------------------- | ------------------------------------------- |
| Masuk                         | `/`                                      | `halaman/masuk.py`                          |
| 00 Beranda                    | `/beranda`                               | `halaman/beranda.py`                        |
| 01 Indikator RIPI             | `/indikator`                             | `halaman/indikator.py`                      |
| 01 Indikator RIPI, departemen | `/indikator?departemen=DTIK`             | `halaman/indikator.py`                      |
| 02 Detail & proyeksi          | `/detail?indikator=LBE4`                 | `halaman/detail_indikator.py`               |
| 03 Perbandingan unit          | `/perbandingan`                          | `halaman/perbandingan.py`                   |
| 04 Publikasi                  | `/publikasi-hki`                         | `bagian/publikasi_hki/publikasi.py`         |
| 04 HKI                        | tab di `/publikasi-hki`                  | `bagian/publikasi_hki/hki.py`               |
| 04 Research group             | tab di `/publikasi-hki`                  | `bagian/publikasi_hki/research_group.py`    |
| 06 Metode Publikasi & HKI     | `/metode`                                | `bagian/metode/publikasi_hki.py`            |
| 06 Metode Penelitian          | tab di `/metode`                         | `bagian/metode/penelitian_pengabdian.py`    |
| 06 Data bersama               | tab di `/metode`                         | `bagian/metode/data_bersama.py`             |
| 07 Data indikator             | `/kelola-data`                           | `bagian/kelola_data/indikator.py`           |
| 08 Kegiatan                   | `/kegiatan`                              | `halaman/kegiatan.py`                       |
| 08 Tambah kegiatan            | tombol di `/kegiatan`                    | `bagian/kegiatan.py`                        |
| 12 Dosen & prodi              | tab di `/kelola-data`                    | `bagian/kelola_data/dosen.py`               |
| 13 Research group             | tab di `/kelola-data`                    | `bagian/kelola_data/research_group.py`      |
| 14 Skema & penanda            | tab di `/kelola-data`                    | `bagian/kelola_data/skema.py`               |
| 15 Dokumen SK                 | tab di `/kelola-data`                    | `bagian/kelola_data/dokumen_sk.py`          |
| 15 Tinjau hasil bacaan        | `/tinjau-sk`                             | `halaman/tinjau_sk.py`                      |

## Hasil pencocokan

Setiap layar dibandingkan dengan gambar ekspor Figma piksel demi piksel pada lebar 1440 px, dengan toleransi geseran 1 px. Selisihnya di bawah 1% di semua layar, kecuali layar yang isinya sengaja diubah seperti ditulis di bawah.

Tampilan paling sesuai di layar selebar 1440 px atau lebih. Di bawah sekitar 1200 px, beberapa kartu menyempit dan sebagian teksnya terpotong.

## Yang tidak bisa persis di Streamlit

- **Jendela Tambah kegiatan:** kotak pilihan Streamlit hanya satu baris. Pilihan yang panjang dipotong dengan "…", sedangkan di Figma turun ke baris kedua. Jendelanya jadi sekitar 34 px lebih pendek.
- **Kotak keterangan grafik saat disorot:** dibuat Plotly, jadi susunan isinya lebih sederhana daripada gambar di Figma.
- **Menu pilihan yang terbuka:** tinggi tiap baris 40 px mengikuti Streamlit, di Figma sekitar 38 px.
- **Setiap pilihan diproses di server**, jadi ada jeda singkat setelah menekan tombol atau mengganti saringan.

Selisih sekitar 1 px pada teks berasal dari cara browser dan Figma membulatkan posisi huruf.

## Yang sengaja berbeda dari Figma

- **Indikator RIPI:** kartu AR5 sampai AR10 dibuat lebih tinggi, karena di Figma grafik kecilnya keluar dari kartu atau terpotong. Halaman jadi sekitar 63 px lebih panjang.
- **Indikator RIPI:** angka di dalam lingkaran capaian diletakkan tepat di tengah.
- **Indikator RIPI, departemen:** pemilih unit menampilkan departemen yang dipilih dan pilihan program studi. Di Figma tertulis "Semua (institusi)".
- **Perbandingan, program studi:** ada pilihan departemen, supaya departemen selain DTIK juga bisa dilihat.
- **Perbandingan:** nama unit di kolom kiri, angka di kolom kanan, dan satu garis target untuk semua batang. Skalanya 0–100%, warnanya menurut status dengan tanda centang atau silang, dan jumlah dosen aktif ditulis di bawah nama unit.
- **Kegiatan dan Publikasi & HKI:** memakai susunan yang sama: empat kartu angka, grafik per tahun, saringan, lalu daftar. Di Figma urutan dan gaya tabelnya berbeda, dan grafik Kegiatan tersembunyi.
- **Semua halaman:** tulisan PENS di menu dan halaman masuk diganti logo PENS, kelompok menu terakhir bernama "Data", dan kaki menu berisi tahun dan nama dashboard.
- **Semua halaman:** menu kiri bisa diciutkan menjadi deretan ikon lewat tombol di samping logo. Pilihannya bertahan selama tab browser tidak dimuat ulang. Kegiatan dan Perbandingan unit diberi ikon berbeda, karena di Figma keduanya sama.
- **Unduhan:** halaman Ekspor laporan serta semua tombol unduh Excel, CSV, dan PDF dihilangkan.
- **Semua halaman:** nama dashboard dilengkapi menjadi Penelitian, Pengabdian, Publikasi & HKI. Di Figma penelitian dan pengabdian belum disebut lengkap.
- **Beranda:** proyeksi indikator menjadi isi utama, satu grafik garis untuk setiap modul. Data nyata digambar melengkung, proyeksinya garis putus-putus yang lurus antartitik supaya tidak memberi kesan pola yang tidak ada di model. Rentang keyakinan tampil saat satu indikator ditekan. Di Figma ada dua daftar status di bawah grafik jumlah per tahun, padahal proyeksi adalah hasil utama kedua model.
- **Beranda:** tautan kedua modul sama bentuknya dan sama tujuannya, yaitu Indikator RIPI yang sudah disaring menurut modulnya. Di Figma yang satu menuju Detail & proyeksi.
- **Beranda:** grafik kegiatan dan luaran dipindah ke paling bawah dan memakai empat garis. Penelitian dan Pengabdian bernuansa biru dengan garis penuh, Publikasi dan HKI bernuansa cokelat dengan garis putus-putus. Di Figma Penelitian dan Pengabdian digabung menjadi satu garis, sehingga tidak setingkat dengan Publikasi dan HKI.
- **Detail & proyeksi:** kalimat penjelas AR5 disusun dari angkanya seperti indikator lain, supaya tetap benar setelah datanya diganti.
- **Beranda dan Kegiatan:** pemilih unit dihilangkan, karena isinya selalu tingkat institusi.
- **Publikasi & HKI:** kartu, grafik, dan tabel mengikuti unit yang dipilih. Tabel dimuat 50 baris, lalu bisa ditambah. Jumlah data ditulis di judul daftar, tidak di nama tab, supaya tab yang terbuka tidak berpindah saat unit diganti.
- **Kolom pencarian:** memakai ikon kaca pembesar. Di Figma sebagian memakai panah seperti menu pilihan.
- **Halaman masuk:** kolom kata sandi berisi petunjuk, bukan titik-titik yang terlihat seperti sudah terisi.
- **Dosen & prodi:** baris NIDN dan NIP diganti jabatan, karena keduanya tidak dimuat.
- **Data bersama:** nama aturan di log pembersihan mengikuti keluaran notebook apa adanya.

## Angka yang berbeda dari Figma

Angka di Figma adalah contoh saat desain dibuat. Dashboard menghitungnya dari basis data.

| Angka                      | Figma                | Dashboard            | Sebab                                                                     |
| -------------------------- | -------------------- | -------------------- | ------------------------------------------------------------------------- |
| Jurnal Q1–Q4               | 512                  | 338                  | Prosiding yang punya kuartil masuk ke seminar, sama dengan notebook AR2   |
| Seminar / prosiding        | 1.098                | 1.026                | Mengikuti definisi di notebook AR3                                        |
| Publikasi lainnya          | 2.034                | 2.280                | Sisa dari dua golongan di atas                                            |
| Tertaut ke dosen           | 87% dan 92%          | 95% dan 95%          | Memakai hasil pemadanan nama terbaru di dataset                           |
| Data dasar per departemen  | publikasi DTIK 1.075 | mengikuti data       | Dihitung dari tautan dosen dan departemen di basis data                   |
| Angka departemen dan prodi | dari hasil lama      | mengikuti data       | Dihitung ulang dari data bersih terbaru, sama dengan hasil di skripsi     |
| Tanggal data               | 8 Des 2026           | mengikuti data       | Tanggal notebook terakhir menulis hasil model                             |
| Dosen aktif per tahun      | 198–239              | 196–239              | Tahun 2021 ada 196 dosen aktif                                            |

## Pengembangan berikutnya

- Ekspor laporan ke Excel dan PDF.
- Pemeriksaan kata sandi di halaman masuk.
- Penyimpanan perubahan di Kegiatan dan Kelola data, termasuk tombol "Tambah dosen" dan "Buka PDF".
- Data asli untuk Penelitian & Pengabdian dan Kelola data, lalu pilihan unit di halaman Kegiatan.
