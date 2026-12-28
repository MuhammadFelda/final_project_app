# Struktur kode

```text
app.py               Mendaftarkan halaman, memasang gaya, menu kiri, dan bilah atas
src/final_project_app/
├── rute.py          Alamat dan judul semua halaman
├── warna.py         Warna Figma untuk dipakai di kode Python (grafik dan ikon)
├── halaman/         Satu file untuk setiap alamat
├── bagian/          Potongan halaman yang terlalu panjang untuk satu file
├── komponen/        Komponen yang dipakai banyak halaman: tabel, tombol, chip, pilihan
├── grafik/          Grafik Plotly
├── kerangka/        Menu kiri, bilah atas, dan pemilih unit
├── gaya/            CSS yang menyamakan tampilan Streamlit dengan Figma
├── data/            Satu-satunya pintu untuk mengambil data
│   └── contoh/      Data contoh dari Figma
├── basisdata/       Koneksi, tabel, dan isi PostgreSQL
├── domain/          Bentuk data dan perhitungan, tanpa Streamlit
└── util/            Fungsi bantu, misalnya format angka
tests/               Tes
```

## Arah ketergantungan

```text
halaman  →  bagian  →  kerangka, komponen, grafik  →  domain, util
   └──────────┴─────→  data  →  basisdata  →  domain, util
```

Kode di kanan tidak mengimpor kode di kirinya. `domain/` dan `util/` tidak memakai Streamlit, jadi mudah dites.

## Aturan

1. **Halaman mengambil data hanya lewat fungsi `ambil_...` di `data/`**, tidak dari `data/contoh/`.
2. **Alamat halaman diambil dari `rute.py`**, tidak ditulis ulang di file lain.
3. **Warna diambil dari `gaya/token.css` dan `warna.py`**, tidak memakai kode warna di komponen.
4. **Pilihan unit, indikator, dan tab disimpan di alamat halaman** (`?departemen=DTIK`), supaya tetap ada saat dimuat ulang dan bisa dibagikan.
5. **Teks dari data masuk ke HTML lewat `Markup("...{}...").format(nilai)`**, tidak lewat f-string. Dengan begitu isi data tidak bisa merusak halaman.
6. **Nama memakai bahasa Indonesia**: `ambil_kegiatan`, `tombol_unduh`.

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
| `publikasi`, `hki`, `penelitian`                | Luaran dan penelitian 2020–2025                             |
| `publikasi_dosen`, `hki_dosen`, `penelitian_dosen` | Tautan ke dosen                                          |
| `research_group`, `anggota_rg`                  | Research group per tahun SK dan anggotanya                  |
| `indikator`, `nilai_indikator`                  | 12 indikator RIPI dan nilai historisnya                     |
| `model`, `proyeksi`, `ketercapaian`             | Hasil regresi, proyeksi, dan perbandingan dengan target     |

Kolom yang tidak ada di Tabel 3.3 ditandai `-- tambahan` di `skema.sql`, misalnya batas selang keyakinan yang dibutuhkan grafik.

`basisdata/isi_data.py` menghapus lalu membuat ulang semua tabel dan mengisinya dari `basisdata/isi/*.csv`. Unit dan indikator diisi dari `domain/unit.py` dan `domain/indikator.py`, supaya tidak ditulis dua kali.

Halaman tidak menulis SQL. Fungsi di `data/` memanggil `kueri()` dari `basisdata/koneksi.py`, lalu mengubah hasilnya menjadi bentuk data di `domain/`. Hasil kueri disimpan 10 menit.

### Memperbarui hasil model

Ganti `nilai_indikator.csv`, `model.csv`, dan `proyeksi.csv` dengan keluaran notebook yang kolomnya sama, lalu jalankan lagi `isi_data`. Tabel `ketercapaian` dihitung otomatis.

### Yang masih data contoh

`data/kegiatan.py`, `data/kelola_data.py`, dan jumlah kegiatan di Beranda. Nilai AR1, AR5–AR8, dan AR10 sudah ada di basis data, tetapi angkanya diambil dari desain Figma, bukan dari `penelitian.csv`.

## Menambah halaman

1. Tambahkan alamatnya di `rute.py`, termasuk ke `SEMUA_RUTE`.
2. Buat file dengan nama yang sama di `halaman/`.
3. Bila perlu muncul di menu kiri, tambahkan di `kerangka/menu.py`.

Tes membuka semua alamat di `SEMUA_RUTE`, jadi halaman baru langsung ikut dites.

## Mengganti versi Streamlit

CSS di `gaya/` mengikuti struktur HTML Streamlit, dan struktur itu bisa berubah antarversi. Karena itu versinya dikunci di `pyproject.toml`. Bila perlu naik versi, buat pull request khusus untuk itu dan periksa semua halaman di browser.
