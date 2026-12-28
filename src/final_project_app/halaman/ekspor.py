"""Halaman Ekspor laporan."""

import streamlit as st

from final_project_app.data.laporan import BagianLaporan, ambil_bagian_laporan
from final_project_app.kerangka.unit import lingkup_unit
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pesan import UNDUH_EXCEL, UNDUH_PDF
from final_project_app.komponen.tombol import tombol_unduh
from final_project_app.komponen.umum import kepala_halaman
from final_project_app.util.format import format_angka


def pilih_isi_laporan() -> list[BagianLaporan]:
    """Menampilkan kotak centang. Mengembalikan bagian yang dicentang."""
    dipilih = []
    with st.container(key="kartu-isi-laporan"):
        tampil(teks("1 · Pilih isi laporan", "t-15 tebal", "h2"))
        tampil(
            teks(
                "Centang bagian yang ingin dimasukkan. Tiap bagian menjadi satu tabel (PDF) atau "
                "satu sheet (Excel).",
                "t-13 redup",
            )
        )
        with st.container(key="kelompok-laporan", horizontal=True, wrap=False):
            for nomor, (judul, daftar) in enumerate(ambil_bagian_laporan().items()):
                with st.container(key=f"kelompok-laporan-{nomor}"):
                    tampil(teks(judul, "t-13 semi redup"))
                    dipilih += [
                        bagian
                        for bagian in daftar
                        if st.checkbox(
                            bagian.label,
                            bagian.dipilih_awal,
                            key=f"bagian-{bagian.id}",
                            width="stretch",
                        )
                    ]
    return dipilih


def unduh_laporan(dipilih: list[BagianLaporan]) -> None:
    jumlah_baris = sum(bagian.jumlah_baris for bagian in dipilih)
    with st.container(key="kartu-unduh-laporan"):
        tampil(teks("2 · Unduh", "t-15 tebal", "h2"))
        with st.container(key="aksi-laporan", horizontal=True, vertical_alignment="center"):
            tombol_unduh("Unduh Excel", "excel", UNDUH_EXCEL, ikon="unduh", disabled=not dipilih)
            tombol_unduh("Unduh PDF", "pdf", UNDUH_PDF, varian="garis", disabled=not dipilih)
            tampil(
                teks(
                    f"{len(dipilih)} bagian · {format_angka(jumlah_baris)} baris · "
                    "format sederhana: judul + tabel per bagian",
                    "t-12 redup",
                )
            )


def unduh_rekap() -> None:
    with st.container(key="kartu-rekap"):
        tampil(teks("Rekap semua unit", "t-15 tebal", "h2"))
        tampil(
            teks(
                "Satu berkas Excel: proyeksi 2029, ketercapaian, dan status untuk institusi, 4 "
                "departemen, dan semua prodi.",
                "t-13 redup",
            )
        )
        tombol_unduh("Unduh rekap semua unit", "rekap", UNDUH_EXCEL, ikon="unduh")


lingkup_unit()
kepala_halaman(
    "Ekspor laporan",
    "Institusi · Politeknik Elektronika Negeri Surabaya · pilih isi laporan dari kedua modul, "
    "lalu unduh.",
)
unduh_laporan(pilih_isi_laporan())
unduh_rekap()
