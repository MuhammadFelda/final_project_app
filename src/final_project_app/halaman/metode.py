"""Halaman Metode & data."""

from final_project_app.bagian.metode import data_bersama, penelitian_pengabdian, publikasi_hki
from final_project_app.komponen.pilihan import tab_halaman
from final_project_app.komponen.umum import kepala_halaman
from final_project_app.publikasi_hki.data import ambil_periode

kepala_halaman(
    "Metode & data",
    "Ke-12 indikator RIPI menggunakan data historis "
    f"{ambil_periode().historis} dan diproyeksikan ke 2029 dengan tren linear tahunan terhadap "
    "target RIPI. Data dosen dan unit dipakai bersama oleh kedua modul.",
)
tab_halaman(
    {
        "Publikasi & HKI": publikasi_hki.tampilkan,
        "Penelitian & Pengabdian": penelitian_pengabdian.tampilkan,
        "Data bersama": data_bersama.tampilkan,
    }
)
