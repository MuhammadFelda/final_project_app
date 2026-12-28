from collections.abc import Sequence
from typing import Any

import streamlit as st

from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pesan import UNDUH_CSV, UNDUH_EXCEL
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.tombol import tombol_unduh
from final_project_app.util.format import format_angka

BARIS_TAMPIL = 200
"""Ribuan baris sekaligus membuat browser berat, jadi sisanya ditemukan lewat pencarian."""


def kepala_daftar(judul: str) -> None:
    """Judul daftar dengan tombol unduh di kanan."""
    with st.container(key="kepala-daftar-luaran", horizontal=True, vertical_alignment="center"):
        tampil(teks(judul, "t-h2", "h2"))
        tombol_unduh("Unduh Excel", "excel", UNDUH_EXCEL, ikon="unduh")
        tombol_unduh("Unduh CSV", "csv", UNDUH_CSV, varian="garis")


def tabel_daftar(
    kolom: Sequence[Kolom], hasil: Sequence[Any], total: int, catatan: str, tinggi: int
) -> None:
    """Tabel yang bisa digulir, dengan keterangan jumlah baris di bawahnya."""
    ditampilkan = hasil[:BARIS_TAMPIL]
    tampil(tabel(kolom, ditampilkan, tinggi=tinggi))
    jumlah = f"Menampilkan {format_angka(len(ditampilkan))} dari "
    if len(hasil) == total:
        jumlah += f"{format_angka(total)} baris"
    else:
        jumlah += f"{format_angka(len(hasil))} baris yang cocok"
    tampil(teks(f"{jumlah} · {catatan}", "t-kecil redup"))
