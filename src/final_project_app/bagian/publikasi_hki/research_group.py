"""Tab Research group."""

from final_project_app.bagian.kegiatan_luaran import (
    cari_teks,
    kartu_daftar,
    kartu_per_tahun,
    kartu_saringan,
)
from final_project_app.grafik.per_tahun import Seri
from final_project_app.komponen.tabel import Kolom
from final_project_app.komponen.umum import baris_kpi
from final_project_app.publikasi_hki.data import ambil_research_group
from final_project_app.warna import BIRU

KOLOM = [
    Kolom("No", 48, lambda rg: rg.no),
    Kolom("Nama research group", 700, lambda rg: rg.nama, kelas="sedang"),
    Kolom("Tahun berdiri", 148, lambda rg: rg.tahun_berdiri, rata="kanan"),
]


def tampilkan() -> None:
    data = ambil_research_group()
    baris_kpi(data.kpi)
    kartu_per_tahun(
        "ar9",
        "Research group berpublikasi bereputasi per tahun (AR9)",
        [Seri("AR9", BIRU, data.ar9_per_tahun)],
        "Research group dan AR9 hanya dihitung di tingkat institusi.",
        persen=True,
    )
    with kartu_saringan("research-group"):
        kata_kunci = cari_teks("Cari nama research group", "research-group")
    kunci = kata_kunci.strip().lower()
    kartu_daftar(
        "research-group",
        "research group",
        KOLOM,
        [rg for rg in data.daftar if kunci in rg.nama.lower()],
        kunci,
        "Daftar research group aktif yang tercatat pada SK tahun terakhir.",
    )
