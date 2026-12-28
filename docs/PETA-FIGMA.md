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
| 05 Ekspor laporan             | `/ekspor`                                | `halaman/ekspor.py`                         |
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

Setiap layar dibandingkan dengan gambar ekspor Figma piksel demi piksel pada lebar 1440 px, dengan toleransi geseran 1 px. Di hampir semua layar, piksel yang berbeda tidak sampai 0,5%. Pengecualiannya Indikator RIPI (2,2%, dan 2,7% saat tabelnya dibuka), karena sebagian kartunya sengaja dibuat lebih tinggi, serta Publikasi (2,6%) dan HKI (1,5%), karena angka dan isi tabelnya memakai data asli.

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
- **Publikasi:** label sumbu dan angka di atas batang diratakan ke tengah batang.

## Angka yang berbeda dari Figma

Angka di Figma adalah contoh saat desain dibuat. Dashboard menghitungnya dari basis data.

| Angka                      | Figma                | Dashboard            | Sebab                                                                     |
| -------------------------- | -------------------- | -------------------- | ------------------------------------------------------------------------- |
| Jurnal Q1–Q4               | 512                  | 338                  | Prosiding yang punya kuartil masuk ke seminar, sama dengan notebook AR2   |
| Seminar / prosiding        | 1.098                | 1.026                | Mengikuti definisi di notebook AR3                                        |
| Publikasi lainnya          | 2.034                | 2.280                | Sisa dari dua golongan di atas                                            |
| Tertaut ke dosen           | 87% dan 92%          | 95% dan 95%          | Memakai hasil pemadanan nama terbaru di dataset                           |
| Data dasar per departemen  | publikasi DTIK 1.075 | publikasi DTIK 1.195 | Dihitung dari tautan dosen dan unit di basis data                         |

## Yang belum berfungsi

- Tabel Publikasi dan HKI menampilkan 200 baris pertama. Sisanya ditemukan lewat pencarian dan rentang tahun.
- Halaman masuk belum memeriksa kata sandi.
- Tombol unduh dan simpan baru menampilkan pesan. Belum ada file yang dibuat dan belum ada data yang disimpan.
- Beberapa tombol di Kelola data, seperti "Tambah dosen" dan "Buka PDF", belum punya layar lanjutan di Figma, jadi belum melakukan apa pun.
- Pilihan unit baru mengubah angka di halaman indikator, detail, dan perbandingan. Halaman lain masih menampilkan angka institusi.
