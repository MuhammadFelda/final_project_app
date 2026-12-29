# Modul Publikasi & HKI

Hasil model Publikasi & HKI dan jalan masuknya ke dashboard. Modelnya sendiri dijalankan di notebook, di folder proyek terpisah bernama `TA Predictive Mining`.

| File atau folder | Isi                                                                                  |
| ---------------- | ------------------------------------------------------------------------------------ |
| `model/`         | Perintah yang membaca keluaran notebook dan menghitung angka tiap departemen dan prodi |
| `hasil/`         | CSV hasil perintah itu, satu file untuk satu tabel. Jangan diubah dengan tangan      |
| `data.py`        | Satu-satunya pintu data. Fungsi `ambil_...` di dalamnya dipanggil semua halaman      |
| `sql.py`         | Kueri PostgreSQL yang dipakai `data.py`                                              |

Tampilannya ada di `halaman/publikasi_hki.py`, `bagian/publikasi_hki/`, dan `bagian/metode/publikasi_hki.py`.

## Memperbarui setelah notebook berubah

1. Jalankan notebook 01, 02, dan 03 sampai selesai.
2. Di folder repo ini, jalankan:

   ```bash
   uv run python -m final_project_app.publikasi_hki.model
   ```

3. Muat ulang halaman dashboard di browser. Dashboard tidak perlu dimatikan.

Perintah itu mengisi PostgreSQL dan menulis ulang `hasil/`. Bila CSV-nya di-commit, dashboard di laptop rekan satu repo ikut memakai angka yang sama setelah `git pull`.

Folder modelnya dicari di sebelah folder repo ini. Bila letaknya lain, isi bagian `[hasil_model]` di `.streamlit/secrets.toml` seperti contoh di `secrets.toml.example`.

Bila ada file yang kurang, kolom yang berubah, atau notebook yang belum selesai, perintah itu berhenti dan menyebutkan masalahnya. Data lama tetap dipakai.

## Isi `model/`

| File           | Tugasnya                                                                              |
| -------------- | ------------------------------------------------------------------------------------- |
| `__main__.py`  | Perintahnya, termasuk pesan yang muncul di terminal                                   |
| `sumber.py`    | Daftar file dan kolom yang dibaca, serta pemeriksaannya                               |
| `pemadanan.py` | Menautkan nama penulis dan inventor ke dosen                                          |
| `hitung.py`    | Nilai indikator tiap departemen dan prodi, serta regresinya                           |
| `susun.py`     | Menyusun isi setiap tabel                                                             |
| `simpan.py`    | Mengisi PostgreSQL dalam satu transaksi, lalu mengganti CSV setelah semuanya berhasil |

- **Angka institusi** (nilai historis, parameter, MAE, RMSE, proyeksi, dan rentangnya) diambil apa adanya dari `outputs/tables/`.
- **Angka departemen dan prodi** tidak disimpan notebook, jadi dihitung di `hitung.py` dengan rumus yang sama dan regresi linear. Bila model di notebook diganti dengan jenis lain, perintahnya memberi peringatan dan `hitung.py` perlu disesuaikan.
- **Nama kolom atau file di notebook berubah:** sesuaikan daftar di awal `sumber.py`.

Repo ini publik. NIP hanya dibaca untuk mencocokkan data tugas belajar dan tidak disimpan. NIDN dan kontak dosen juga tidak boleh ikut.
