"""Tab HKI."""

from markupsafe import Markup

from final_project_app.bagian.publikasi_hki.umum import kepala_daftar, tabel_daftar
from final_project_app.data.luaran import ambil_hki
from final_project_app.domain.luaran import FilterLuaran
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tabel import Kolom
from final_project_app.komponen.umum import baris_kpi, daftar_bar
from final_project_app.util.format import format_angka

KOLOM = [
    Kolom("Tahun", 70, lambda h: h.tahun),
    Kolom("Judul", 398, lambda h: h.judul),
    Kolom("Kategori", 150, lambda h: h.kategori),
    Kolom("Sumber", 160, lambda h: h.sumber),
    Kolom("Inventor PENS", 260, lambda h: teks(h.inventor, "nama-inventor"), kelas="biru"),
]


def tampilkan(saringan: FilterLuaran) -> None:
    data = ambil_hki()
    terbanyak = max(jumlah for _, jumlah in data.per_kategori)
    hasil = [
        h
        for h in data.daftar
        if saringan.cocok_tahun(h.tahun) and saringan.cocok_teks(h.judul, h.semua_inventor)
    ]

    baris_kpi(data.kpi)
    tampil(
        Markup(
            '<section class="kartu kartu-lembut kartu-bayangan j16">'
            '<h2 class="t-h3">HKI menurut kategori · 2020–2025</h2>{}</section>'
        ).format(
            daftar_bar(
                (label, jumlah / terbanyak, format_angka(jumlah))
                for label, jumlah in data.per_kategori
            )
        )
    )
    kepala_daftar(f"{format_angka(len(data.daftar))} HKI · 2020–2025")
    tabel_daftar(
        KOLOM, hasil, len(data.daftar), "gulir tabel atau pakai kotak Cari di atas", tinggi=324
    )
