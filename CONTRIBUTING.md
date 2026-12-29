# Cara bekerja berdua

Aturan utamanya: `main` selalu bisa dijalankan. Semua perubahan masuk lewat pull request.

## Alur kerja

1. Ambil versi terbaru dan buat branch baru.

   ```bash
   git checkout main
   git pull
   git checkout -b fitur/tambah-kegiatan
   ```

2. Kerjakan satu hal saja di branch itu.
3. Sebelum mengunggah, jalankan ketiganya sampai lulus:

   ```bash
   uv run ruff format .
   uv run ruff check . --fix
   uv run pytest
   ```

   Tes butuh PostgreSQL yang menyala. Isinya dibuat di basis data terpisah, `dashboard_pens_uji`.

4. Unggah branch dan buka pull request ke `main`.
5. Teman satu tim membaca perubahannya. Setelah disetujui dan pemeriksaan otomatis hijau, gabungkan.

Supaya tidak saling menimpa:

- **Data dan model** sudah dipisah menurut modulnya. Publikasi & HKI di `publikasi_hki/`, Penelitian & Pengabdian di `penelitian_pengabdian/`. Ubah milik modulmu saja. Alasannya ada di [Dua modul, satu dashboard](docs/ARSITEKTUR.md#dua-modul-satu-dashboard).
- **Tampilan** dibagi per halaman: file di `halaman/` dan foldernya di `bagian/`. Beri tahu dulu sebelum mengubah `komponen/`, `domain/`, atau `gaya/`, karena dipakai semua halaman.

## Pustaka Python

Pustaka diatur dengan uv, bukan pip.

- Menambah pustaka: `uv add nama-pustaka`. Untuk alat bantu seperti pytest: `uv add --dev nama-pustaka`.
- Simpan perubahan `pyproject.toml` dan `uv.lock` di commit yang sama. `uv.lock` jangan diubah dengan tangan.
- Setelah `git pull`, tidak perlu memasang ulang. `uv run` menyesuaikan pustaka secara otomatis.

## Nama branch

| Awalan       | Untuk                                       |
| ------------ | ------------------------------------------- |
| `fitur/`     | Kemampuan baru, misalnya `fitur/masuk-sso`  |
| `perbaikan/` | Memperbaiki yang salah                      |
| `rapikan/`   | Merapikan kode tanpa mengubah cara kerjanya |
| `dokumen/`   | Panduan dan catatan                         |

## Pesan commit

Formatnya `jenis: apa yang berubah`, misalnya `feat: menambah filter tahun di halaman HKI`.

Jenis yang dipakai: `feat` (kemampuan baru), `fix` (perbaikan), `refactor` (merapikan), `test`, `docs`, `style` (tampilan), dan `chore` (alat dan pengaturan).

## Yang tidak boleh masuk repo

- File `.env`, `.streamlit/secrets.toml`, kata sandi, dan kunci API
- Data pribadi dosen seperti NIP, NIDN, tanggal lahir, email, dan nomor telepon. Repo ini publik; yang disepakati boleh hanya nama dan unitnya
