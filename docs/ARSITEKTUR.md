# Struktur kode

```text
app.py                       Mendaftarkan halaman, memasang gaya, menu kiri, dan bilah atas
src/final_project_app/
├── rute.py                  Alamat dan judul semua halaman
├── warna.py                 Warna Figma untuk dipakai di kode Python (grafik dan ikon)
├── halaman/                 Satu file untuk setiap alamat
├── bagian/                  Potongan halaman yang terlalu panjang untuk satu file
├── komponen/                Komponen yang dipakai banyak halaman: tabel, tombol, chip, pilihan
├── grafik/                  Grafik Plotly
├── kerangka/                Menu kiri, bilah atas, dan pemilih unit
├── gaya/                    CSS yang menyamakan tampilan Streamlit dengan Figma
├── publikasi_hki/           Modul Publikasi & HKI: model, hasil, dan pintu datanya
├── penelitian_pengabdian/   Modul Penelitian & Pengabdian: kerangka model dan pintu datanya
├── data/                    Data untuk halaman yang memakai kedua modul, dan Kelola data
├── basisdata/               Koneksi dan tabel PostgreSQL
├── domain/                  Bentuk data dan perhitungan, tanpa Streamlit
└── util/                    Fungsi bantu, misalnya format angka
tests/                       Tes
```

## Arah ketergantungan

```text
halaman  →  bagian  →  kerangka, komponen, grafik  →  domain, util
   └──────────┴─────→  data  →  publikasi_hki, penelitian_pengabdian  →  basisdata  →  domain, util

publikasi_hki/model  →  basisdata, domain        (dijalankan dari terminal, tidak dipakai halaman)
```

Kode di kanan tidak mengimpor kode di kirinya. `domain/` dan `util/` tidak memakai Streamlit, jadi mudah dites.

## Aturan

1. **Halaman mengambil data hanya lewat fungsi `ambil_...`** di `data/`, `publikasi_hki/data.py`, dan `penelitian_pengabdian/data.py`, tidak langsung dari kueri atau data contoh.
2. **Alamat halaman diambil dari `rute.py`**, tidak ditulis ulang di file lain.
3. **Warna diambil dari `gaya/token.css` dan `warna.py`**, tidak memakai kode warna di komponen.
4. **Pilihan unit, indikator, dan tab disimpan di alamat halaman** (`?departemen=DTIK`), supaya tetap ada saat dimuat ulang dan bisa dibagikan.
5. **Teks dari data masuk ke HTML lewat `Markup("...{}...").format(nilai)`**, tidak lewat f-string. Dengan begitu isi data tidak bisa merusak halaman.
6. **Nama memakai bahasa Indonesia**: `ambil_kegiatan`, `tombol_formulir`.

## Cara kerja tampilan

Bagian yang hanya dibaca (kartu, tabel, label) ditulis sebagai HTML lewat `tampil()`. Bagian yang bisa ditekan atau diisi memakai widget Streamlit asli, lalu dirapikan dengan CSS.

CSS menemukan widget lewat `key`. Streamlit mengubah `key="tombol-kecil-simpan"` menjadi kelas `st-key-tombol-kecil-simpan`, dan `gaya/widget.css` mengatur semua yang diawali `tombol-kecil`. Jadi awalan `key` menentukan tampilan:

| Awalan `key`                          | Tampilan                                        |
| ------------------------------------- | ----------------------------------------------- |
| `kartu-`, `kartu-bayangan-`           | Kotak putih, dengan atau tanpa bayangan         |
| `tombol-sedang-`, `tombol-kecil-`     | Ukuran tombol, dipasang otomatis oleh `tombol()` |
| `isian-kecil`                         | Kotak isian yang lebih kecil                    |
| `chip-primer-`, `chip-sukses-`        | Tombol berbentuk chip dengan warnanya           |
| `tautan-`                             | Tautan teks                                     |

| File CSS        | Isi                                               |
| --------------- | ------------------------------------------------- |
| `token.css`     | Warna, ukuran teks, dan bayangan dari Figma       |
| `kerangka.css`  | Menu kiri, bilah atas, dan jarak halaman          |
| `widget.css`    | Tombol, isian, tab, dialog, dan widget lain       |
| `komponen.css`  | Kartu, tabel, chip, dan komponen HTML             |
| `halaman.css`   | Pengaturan khusus satu halaman                    |

Jangan menulis tanda `<` di file CSS, termasuk di komentar. Streamlit membuang seluruh gaya bila menemukannya. Tes di `tests/test_gaya.py` menjaganya.

## Basis data

Tabelnya mengikuti Tabel 3.3 dan ERD Gambar 3.8 di proposal, ditulis di `basisdata/skema.sql`.

| Tabel                                           | Isi                                                         |
| ----------------------------------------------- | ----------------------------------------------------------- |
| `unit`                                          | PENS, departemen, dan program studi                         |
| `dosen`, `dosen_tahunan`                        | Nama dan unit dosen, serta status aktifnya per tahun        |
| `publikasi`, `hki`, `penelitian`                | Luaran dan penelitian                                       |
| `publikasi_dosen`, `hki_dosen`, `penelitian_dosen` | Tautan ke dosen                                          |
| `research_group`, `anggota_rg`                  | Research group per tahun SK dan anggotanya                  |
| `indikator`, `nilai_indikator`                  | 12 indikator RIPI dan nilai historisnya                     |
| `model`, `proyeksi`, `ketercapaian`             | Hasil regresi, proyeksi, dan perbandingan dengan target     |
| `log_pembersihan`, `pembaruan`                  | Catatan pembersihan data, tanggal hasil model, versi isi    |

Kolom dan tabel yang tidak ada di Tabel 3.3 ditandai `-- tambahan` di `skema.sql`, misalnya batas selang keyakinan yang dibutuhkan grafik.

Halaman tidak menulis SQL. Fungsi di `publikasi_hki/data.py` memanggil `kueri()` dari `basisdata/koneksi.py`, lalu mengubah hasilnya menjadi bentuk data di `domain/`.

### Basis data diisi otomatis

CSV di `publikasi_hki/hasil/` adalah sumbernya, PostgreSQL adalah salinannya. Setiap halaman dibuka, `segarkan_data()` di `koneksi.py` membandingkan isi CSV dan `skema.sql` dengan yang tercatat di `pembaruan.versi`:

- **Sama:** halaman langsung ditampilkan.
- **Berbeda, atau tabelnya belum ada:** `isi_data.py` membuat ulang semua tabel dalam satu transaksi, lalu hasil bacaan yang disimpan dibuang supaya angka lama tidak tampil lagi.

Unit dan indikator diisi dari `domain/unit.py` dan `domain/indikator.py`, supaya tidak ditulis dua kali. Perubahan langsung di PostgreSQL, misalnya lewat pgAdmin, hilang saat CSV berubah. Ini perlu diatur ulang bila nanti pengguna bisa menyimpan data dari dashboard.

## Dua modul, satu dashboard

Model Publikasi & HKI dan model Penelitian & Pengabdian dikerjakan orang yang berbeda. Masing-masing punya satu folder dengan susunan yang sama, dan keduanya tidak saling memanggil:

```text
notebook Publikasi & HKI       →  publikasi_hki/          →  data.py  ┐
                                                                      ├→  data/  →  halaman
model Penelitian & Pengabdian  →  penelitian_pengabdian/  →  data.py  ┘
```

|                   | Publikasi & HKI                                               | Penelitian & Pengabdian                                               |
| ----------------- | ------------------------------------------------------------- | --------------------------------------------------------------------- |
| Folder            | `publikasi_hki/`                                              | `penelitian_pengabdian/`                                              |
| Indikator         | LBE4, LBE5, AR2, AR3, AR4, AR9                                | AR1, AR5, AR6, AR7, AR8, AR10                                         |
| Status            | Tersambung ke hasil notebook                                  | Kerangka dengan data contoh                                           |
| Penjelasan metode | `bagian/metode/publikasi_hki.py`                              | `bagian/metode/penelitian_pengabdian.py`                              |
| Halaman           | Publikasi & HKI                                               | Kegiatan Penelitian & Pengabdian                                      |
| Panduan           | [README modul](../src/final_project_app/publikasi_hki/README.md) | [README modul](../src/final_project_app/penelitian_pengabdian/README.md) |

Folder modul dinamai menurut isinya, bukan orangnya, supaya tetap benar bila yang mengerjakan berganti. Isinya hanya model, hasil, dan pintu datanya. Tampilan berada di luar modul karena Beranda, Indikator, Detail, dan Perbandingan menampilkan keduanya sekaligus dan memakai komponen yang sama. `data/` menggabungkan kedua modul untuk halaman bersama itu.

Pemisahan ini membuat model bisa diganti tanpa menyentuh tampilan, dan tampilan bisa diubah tanpa menyentuh model.

### Halaman Kegiatan dan Publikasi & HKI

Kedua halaman memakai kerangka yang sama dari `bagian/kegiatan_luaran.py`: empat kartu angka, grafik per tahun, saringan, lalu daftar. Isi kartu, saringan, dan kolomnya berbeda karena datanya berbeda. Ubah kerangkanya di satu file itu, supaya keduanya tetap sama.

### Yang masih data contoh

- Kegiatan serta nilai AR1, AR5–AR8, dan AR10, di `penelitian_pengabdian/contoh.py`. Beranda dan halaman Kegiatan memberi keterangannya.
- Semua isi halaman Kelola data, di `data/contoh/kelola_data.py`.

## Supaya tetap ringan

- **Koneksi dipakai bersama.** `basisdata/koneksi.py` membuka satu koneksi PostgreSQL dan menyambung ulang bila terputus.
- **Hasil bacaan disimpan satu jam** atau sampai basis data diisi ulang. Fungsi `ambil_...` memakai `st.cache_resource`, jadi semua pengguna berbagi objek yang sama. Karena itu hasilnya hanya boleh dibaca, tidak diubah di halaman.
- **Figur Plotly disimpan.** Tiap file di `grafik/` memisahkan `_susun_figur`, yang hasilnya disimpan, dari fungsi yang menampilkannya.
- **Batang perbandingan unit dibuat dari HTML**, bukan Plotly, di `komponen/skala.py`.
- **Saringan Publikasi & HKI dan grafik proyeksi Beranda memakai `st.fragment`.** Saat pengguna mencari atau menyorot indikator, hanya bagian itu yang dijalankan ulang.
- **Tabel dimuat 50 baris** setiap kali, lalu ditambah lewat tombol di bawahnya.

## Menambah halaman

1. Tambahkan alamatnya di `rute.py`, termasuk ke `SEMUA_RUTE`.
2. Buat file dengan nama yang sama di `halaman/`.
3. Bila perlu muncul di menu kiri, tambahkan di `kerangka/menu.py`.

Tes membuka semua alamat di `SEMUA_RUTE`, jadi halaman baru langsung ikut dites.

## Mengganti versi Streamlit

CSS di `gaya/` mengikuti struktur HTML Streamlit, dan struktur itu bisa berubah antarversi. Karena itu versinya dikunci di `pyproject.toml`. Bila perlu naik versi, buat pull request khusus untuk itu dan periksa semua halaman di browser.
