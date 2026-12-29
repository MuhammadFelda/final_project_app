"""Pesan singkat di pojok kanan bawah."""

import streamlit as st

_KUNCI = "pesan-tertunda"

BELUM_TERSEDIA = "Fitur ini belum tersedia"


def tunda_pesan(isi: str) -> None:
    """Menyimpan pesan untuk ditampilkan setelah halaman dimuat ulang atau berpindah."""
    st.session_state[_KUNCI] = isi


def tampilkan_pesan_tertunda() -> None:
    if isi := st.session_state.pop(_KUNCI, None):
        st.toast(isi)
