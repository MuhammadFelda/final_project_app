"""Menampilkan potongan HTML.

Semua komponen tanpa interaksi mengembalikan `Markup`. Isi yang dimasukkan lewat
`Markup("…{}…").format(nilai)` otomatis diamankan, jadi teks dari data tidak bisa merusak halaman.
"""

from collections.abc import Iterable

import streamlit as st
from markupsafe import Markup


def gabung(potongan: Iterable[Markup]) -> Markup:
    return Markup("").join(potongan)


def tampil(isi: Markup, lebar: str | int = "stretch") -> None:
    st.html(str(isi), width=lebar)


def teks(isi: str, kelas: str, tag: str = "p") -> Markup:
    """Satu elemen teks, misalnya `teks("Riwayat proses", "t-h2", "h2")`."""
    return Markup('<{tag} class="{kelas}">{isi}</{tag}>').format(tag=tag, kelas=kelas, isi=isi)
