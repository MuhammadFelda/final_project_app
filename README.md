# Dashboard Kinerja Publikasi & HKI PENS

Dashboard untuk memantau capaian dan proyeksi 12 indikator RIPI PENS dari data publikasi, HKI, penelitian, dan pengabdian. Seluruhnya ditulis dengan Python: tampilan memakai [Streamlit](https://streamlit.io), grafik memakai [Plotly](https://plotly.com/python/), dan data disimpan di [PostgreSQL](https://www.postgresql.org).

![Halaman Beranda](docs/gambar/beranda.png)

> **Status:** semua tampilan sudah jadi sesuai Figma. Publikasi, HKI, research group, dan hasil regresi dibaca dari PostgreSQL. Kegiatan Penelitian & Pengabdian serta Kelola data masih memakai data contoh.

## Menjalankan di laptop

Butuh [Git](https://git-scm.com), [PostgreSQL](https://www.enterprisedb.com/downloads/postgres-postgresql-downloads), dan [uv](https://docs.astral.sh/uv/getting-started/installation/). Python tidak perlu dipasang sendiri, karena uv mengunduh versi yang cocok.

1. Pasang PostgreSQL. Biarkan semua pilihan bawaannya, dan catat kata sandi yang kamu buat.
2. Pasang uv lewat PowerShell, lalu tutup dan buka lagi terminalnya:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

3. Ambil kodenya:

   ```bash
   git clone https://github.com/MuhammadFelda/final_project_app.git
   cd final_project_app
   ```

4. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu ganti isinya dengan kata sandi PostgreSQL kamu:

   ```bash
   cp .streamlit/secrets.toml.example .streamlit/secrets.toml
   ```

5. Buat dan isi basis datanya. Cukup sekali, atau setiap kali isi `basisdata/` berubah:

   ```bash
   uv run python -m final_project_app.basisdata.isi_data
   ```

6. Jalankan dashboard:

   ```bash
   uv run streamlit run app.py
   ```

Pustaka terpasang otomatis saat uv pertama kali dijalankan. Browser terbuka di http://localhost:8501. Tekan **Masuk** untuk membuka Beranda. Halaman masuk belum memeriksa kata sandi.

Untuk menghentikan, tekan `Ctrl + C` di terminal.

### Lewat VS Code

1. Buka folder `final_project_app` lewat **File > Open Folder**.
2. Buka terminal lewat **Terminal > New Terminal**.
3. Jalankan `uv run streamlit run app.py`.
4. Supaya VS Code mengenali pustakanya, tekan `Ctrl + Shift + P`, pilih **Python: Select Interpreter**, lalu pilih yang ada di folder `.venv`.

## Perintah

| Perintah                                                | Kegunaan                                                 |
| ------------------------------------------------------- | -------------------------------------------------------- |
| `uv run streamlit run app.py`                           | Menjalankan dashboard                                    |
| `uv run python -m final_project_app.basisdata.isi_data` | Menghapus isi basis data lalu mengisinya lagi            |
| `uv add nama-pustaka`                                   | Menambah pustaka                                         |
| `uv run ruff format .`                                  | Merapikan format kode                                    |
| `uv run ruff check . --fix`                             | Memeriksa aturan kode dan memperbaiki yang bisa otomatis |
| `uv run pytest`                                         | Menjalankan tes di basis data terpisah                   |

## Isi repo

```text
.
├── app.py                    Titik masuk dashboard
├── src/final_project_app/    Kode dashboard
├── tests/                    Tes
├── static/fonts/             Huruf Plus Jakarta Sans
├── docs/                     Panduan untuk yang mengerjakan
├── .streamlit/               Tema Streamlit dan contoh pengaturan PostgreSQL
├── pyproject.toml            Daftar pustaka dan pengaturan alat
└── uv.lock                   Versi pasti setiap pustaka, diatur uv
```

## Panduan

- [Struktur kode](docs/ARSITEKTUR.md): letak setiap bagian, aturan penamaan, dan cara menyambungkan model
- [Peta Figma](docs/PETA-FIGMA.md): layar Figma, alamat halaman, file kodenya, dan perbedaan yang diketahui
- [Cara bekerja berdua](CONTRIBUTING.md): branch, commit, dan pull request
- [Desain di Figma](https://www.figma.com/design/u86JKtuPjbcN6ap1B4apJM/Dashboard-Kinerja-Publikasi---HKI-PENS)
