"""Tab Research group."""

from markupsafe import Markup

from final_project_app.bagian.publikasi_hki.umum import kepala_daftar, tabel_daftar
from final_project_app.data.luaran import ambil_research_group
from final_project_app.domain.luaran import FilterLuaran
from final_project_app.komponen.html import tampil
from final_project_app.komponen.tabel import Kolom
from final_project_app.komponen.umum import baris_kpi, daftar_bar
from final_project_app.util.format import format_persen

KOLOM = [
    Kolom("No", 60, lambda rg: rg.no),
    Kolom("Nama research group", 358, lambda rg: rg.nama),
    Kolom("Fokus", 260, lambda rg: rg.fokus),
    Kolom("Dasar", 220, lambda rg: rg.dasar),
    Kolom("Status", 140, lambda rg: rg.status),
]
LEBAR_BAR_PENUH = 648 / 900


def tampilkan(saringan: FilterLuaran) -> None:
    data = ambil_research_group()
    hasil = [rg for rg in data.daftar if saringan.cocok_teks(rg.nama, rg.fokus)]

    baris_kpi(data.kpi)
    tampil(
        Markup(
            '<section class="kartu kartu-lembut kartu-bayangan j16"><h2 class="t-h3">'
            "AR9 · Research group berpublikasi bereputasi per tahun</h2>{}</section>"
        ).format(
            daftar_bar(
                (
                    (str(tahun), nilai / 100, format_persen(nilai))
                    for tahun, nilai in data.capaian_ar9
                ),
                LEBAR_BAR_PENUH,
            )
        )
    )
    total = len(data.daftar)
    kepala_daftar(f"{total} research group")
    tabel_daftar(KOLOM, hasil, total, "AR9 hanya dihitung di tingkat institusi", tinggi=264)
