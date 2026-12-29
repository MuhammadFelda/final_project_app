"""Saringan yang dipakai bersama oleh ketiga tab."""

import streamlit as st

from final_project_app.bagian.kegiatan_luaran import (
    cari_teks,
    kartu_saringan,
    pilih_rentang_tahun,
)
from final_project_app.domain.luaran import FilterLuaran
from final_project_app.publikasi_hki.data import ambil_periode


def saringan_luaran() -> FilterLuaran:
    """Kuncinya sama di semua tab, jadi isinya tetap ada saat berpindah tab."""
    with (
        kartu_saringan("luaran"),
        st.container(key="saringan-luaran", horizontal=True, vertical_alignment="bottom"),
    ):
        kata_kunci = cari_teks("Cari judul, nama, atau terbitan", "luaran")
        rentang = pilih_rentang_tahun(ambil_periode(), "luaran")
    return FilterLuaran(kata_kunci, *rentang)
