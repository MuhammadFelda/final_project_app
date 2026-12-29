"""Daftar panjang yang dimuat bertahap."""

from collections.abc import Hashable, Sequence
from typing import Any

import streamlit as st

from final_project_app.komponen.tombol import tombol

BARIS_PER_MUAT = 50
"""Ribuan baris sekaligus membuat browser berat."""


def batas_baris(nama: str, saringan: Hashable) -> int:
    """Banyaknya baris yang ditampilkan. Kembali ke awal setiap saringan berubah."""
    saringan_terakhir, batas = st.session_state.get(f"batas-{nama}", (saringan, BARIS_PER_MUAT))
    return batas if saringan_terakhir == saringan else BARIS_PER_MUAT


def tombol_muat(nama: str, hasil: Sequence[Any], saringan: Hashable) -> None:
    """Tombol untuk memuat baris berikutnya. Tidak muncul bila semuanya sudah tampil."""
    sisa = len(hasil) - batas_baris(nama, saringan)
    if sisa > 0:
        tombol(
            f"Muat {min(BARIS_PER_MUAT, sisa)} baris lagi",
            f"muat-{nama}",
            varian="netral",
            ukuran="mini",
            on_click=_tambah_batas,
            args=(nama, saringan),
        )


def _tambah_batas(nama: str, saringan: Hashable) -> None:
    batas = batas_baris(nama, saringan) + BARIS_PER_MUAT
    st.session_state[f"batas-{nama}"] = (saringan, batas)
