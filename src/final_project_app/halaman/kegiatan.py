"""Halaman Kegiatan Penelitian & Pengabdian."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.kegiatan import formulir_kegiatan, kegiatan_tambahan
from final_project_app.data.kegiatan import ambil_kegiatan
from final_project_app.domain.kegiatan import (
    PENELITIAN,
    PENGABDIAN,
    DataKegiatan,
    FilterKegiatan,
    Kegiatan,
    saring_kegiatan,
)
from final_project_app.kerangka.unit import lingkup_unit
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.pesan import UNDUH_EXCEL, UNDUH_PDF
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.tombol import tombol, tombol_unduh
from final_project_app.komponen.umum import baris_kpi, kepala_halaman
from final_project_app.util.format import format_angka

SEMUA_JENIS = "Semua"
WARNA_JENIS = {PENELITIAN: "teks-penelitian", PENGABDIAN: "amber"}


def _teks_potong(isi: str) -> Markup:
    """Teks yang dipotong bila terlalu panjang. Teks lengkap muncul saat disorot."""
    return Markup('<span title="{0}">{0}</span>').format(isi)


KOLOM = [
    Kolom("Tahun", 48, lambda k: k.tahun),
    Kolom("Judul", 242, lambda k: _teks_potong(k.judul), kelas="potong sedang"),
    Kolom("Jenis", 86, lambda k: teks(k.jenis, f"semi {WARNA_JENIS[k.jenis]}", "span")),
    Kolom("Skema", 200, lambda k: _teks_potong(k.skema), kelas="potong"),
    Kolom("Ketua", 170, lambda k: k.ketua, kelas="potong"),
    Kolom("Prodi ketua", 190, lambda k: _teks_potong(k.prodi_ketua or "—"), kelas="potong"),
]


def tren_dan_skema(data: DataKegiatan) -> None:
    tahun_terakhir = data.per_tahun[-1][0]
    per_tahun = gabung(
        Markup(
            '<p class="rincian redup"><span>{}</span><span>{} penelitian</span>'
            "<span>{} pengabdian{}</span></p>"
        ).format(
            tahun,
            penelitian,
            pengabdian,
            " · bisa belum lengkap" if tahun == tahun_terakhir else "",
        )
        for tahun, penelitian, pengabdian in data.per_tahun
    )
    per_skema = gabung(
        Markup(
            '<p class="rincian"><span class="redup">{}</span><b class="sedang">{}</b></p>'
        ).format(jumlah, skema)
        for skema, jumlah in data.skema_terbanyak
    )
    tampil(
        Markup(
            '<div class="kotak-rincian"><h3 class="t-13 tebal">Kegiatan per tahun (penelitian / '
            'pengabdian)</h3>{}<h3 class="t-13 tebal">Skema terbanyak</h3>{}</div>'
        ).format(per_tahun, per_skema)
    )


def kartu_saringan(data: DataKegiatan, daftar: Sequence[Kegiatan]) -> tuple[list[Kegiatan], int]:
    """Menampilkan saringan. Mengembalikan kegiatan yang cocok dan jumlah seluruhnya."""
    skema = list(dict.fromkeys(kegiatan.skema for kegiatan in data.daftar))
    with st.container(key="kartu-isian-kecil-saringan"):
        with st.container(key="saringan-kegiatan", horizontal=True, vertical_alignment="bottom"):
            kata_kunci = st.text_input(
                "Cari judul atau ketua",
                key="panah-cari-kegiatan",
                placeholder="Cari judul, ketua, mitra…",
                live=True,
            )
            jenis = st.segmented_control(
                "Jenis", [SEMUA_JENIS, PENELITIAN, PENGABDIAN], default=SEMUA_JENIS, required=True
            )
            tahun = st.selectbox(
                "Tahun",
                [None, *range(2026, 2020, -1)],
                format_func=lambda nilai: str(nilai) if nilai else "2021 – 2026",
                width=170,
                filter_mode=None,
            )
            pilihan_skema = st.selectbox(
                "Skema",
                skema,
                index=None,
                placeholder=f"Semua skema ({data.jumlah_skema})",
                width=230,
                filter_mode=None,
            )
        with st.container(key="aksi-kegiatan", horizontal=True, vertical_alignment="center"):
            belum_tertaut = st.checkbox(
                f"Hanya ketua yang belum tertaut ke data dosen ({data.ketua_belum_tertaut})",
                width="stretch",
            )
            saringan = FilterKegiatan(
                kata_kunci,
                None if jenis == SEMUA_JENIS else jenis,
                tahun,
                pilihan_skema,
                belum_tertaut,
            )
            hasil = saring_kegiatan(daftar, saringan)
            jumlah = data.total + len(kegiatan_tambahan())
            if saringan != FilterKegiatan():
                jumlah = len(hasil)
            tampil(
                teks(f"{format_angka(jumlah)} kegiatan ditampilkan", "t-13 semi redup"),
                lebar="content",
            )
            tombol_unduh("Unduh Excel", "excel", UNDUH_EXCEL, varian="netral", ukuran="mini")
            tombol_unduh("Unduh PDF", "pdf", UNDUH_PDF, ukuran="mini")
    return hasil, jumlah


data = ambil_kegiatan()

lingkup_unit()
kepala_halaman(
    "Kegiatan Penelitian & Pengabdian",
    "Institusi · Politeknik Elektronika Negeri Surabaya · ringkasan dan daftar kegiatan.",
)
baris_kpi(data.kpi)
with expander("Tren per tahun dan skema terbanyak", "grafik + 6 skema", "tren", ringkas=True):
    tren_dan_skema(data)
hasil, jumlah = kartu_saringan(data, [*kegiatan_tambahan(), *data.daftar])

with st.container(key="kartu-daftar-kegiatan"):
    with st.container(key="kepala-daftar-kegiatan", horizontal=True, vertical_alignment="center"):
        tampil(teks("Daftar kegiatan", "t-16 tebal", "h2"))
        if tombol("+ Tambah kegiatan", "tambah-kegiatan", varian="netral", ukuran="mini"):
            formulir_kegiatan()
    tampil(tabel(KOLOM, hasil, "ringan"))
    tampil(
        teks(
            f"Baris 1–{len(hasil)} dari {format_angka(jumlah)} · "
            "gulir di tabel untuk melihat lebih banyak",
            "t-12 redup",
        )
    )
    tampil(
        teks(
            "Data pribadi dosen (NIP, tanggal lahir) tidak ditampilkan. Jenis kegiatan menentukan "
            "warna: biru penelitian, emas pengabdian.",
            "t-12 redup",
        )
    )
