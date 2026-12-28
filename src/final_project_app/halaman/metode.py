"""Halaman Metode & data."""

from final_project_app.bagian.metode import data_bersama, penelitian_pengabdian, publikasi_hki
from final_project_app.komponen.pilihan import tab_halaman
from final_project_app.komponen.umum import kepala_halaman

kepala_halaman(
    "Metode & data",
    "Ke-12 indikator RIPI diproyeksikan ke 2029 dengan tren linear tahunan dan dibandingkan dengan "
    "target RIPI. Publikasi & HKI memakai data 2020–2025, Penelitian & Pengabdian memakai data "
    "2021–2026. Data dosen dan unit dipakai bersama.",
)
tab_halaman(
    {
        "Publikasi & HKI": publikasi_hki.tampilkan,
        "Penelitian & Pengabdian": penelitian_pengabdian.tampilkan,
        "Data bersama": data_bersama.tampilkan,
    }
)
