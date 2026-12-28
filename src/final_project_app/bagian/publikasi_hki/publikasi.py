"""Tab Publikasi."""

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.publikasi_hki.umum import kepala_daftar, tabel_daftar
from final_project_app.data.luaran import ambil_publikasi
from final_project_app.domain.luaran import FilterLuaran
from final_project_app.grafik.publikasi import grafik_publikasi
from final_project_app.komponen.html import tampil
from final_project_app.komponen.tabel import Kolom
from final_project_app.komponen.umum import baris_kpi, legenda
from final_project_app.util.format import format_angka, format_persen

KOLOM = [
    Kolom("Tahun", 70, lambda p: p.tahun),
    Kolom("Judul", 358, lambda p: p.judul),
    Kolom("Jenis", 150, lambda p: p.jenis),
    Kolom("Terbitan", 260, lambda p: p.terbitan),
    Kolom("Dosen PENS", 200, lambda p: p.dosen, kelas="biru"),
]
LEGENDA = [
    ("Jurnal Q1–Q4", "grafik-biru"),
    ("Seminar/prosiding", "grafik-amber"),
    ("Lainnya", "grafik-abu"),
]


def tampilkan(saringan: FilterLuaran) -> None:
    data = ambil_publikasi()
    hasil = [
        p
        for p in data.daftar
        if saringan.cocok_tahun(p.tahun) and saringan.cocok_teks(p.judul, p.terbitan, p.semua_dosen)
    ]

    baris_kpi(data.kpi)
    with st.container(key="kartu-bayangan-publikasi"):
        tampil(
            Markup(
                '<header class="deret renggang"><h2 class="t-h3">'
                "Publikasi per tahun menurut jenis</h2>{}</header>"
            ).format(legenda(LEGENDA))
        )
        grafik_publikasi(data.per_tahun)
    kepala_daftar(f"{format_angka(len(data.daftar))} publikasi · 2020–2025")
    belum_tertaut = sum(not p.semua_dosen for p in data.daftar) / len(data.daftar) * 100
    tabel_daftar(
        KOLOM,
        hasil,
        len(data.daftar),
        "gulir tabel atau pakai kotak Cari di atas. Kolom Dosen PENS hasil pemadanan nama; "
        f"{format_persen(belum_tertaut, 0)} publikasi belum tertaut. Jenis digolongkan dari "
        "jenis dan kuartil terbitan, sama dengan notebook.",
        tinggi=384,
    )
