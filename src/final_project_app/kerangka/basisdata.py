"""Menyiapkan data sebelum halaman ditampilkan, atau menampilkan petunjuk bila gagal."""

import psycopg
import streamlit as st

from final_project_app.basisdata.koneksi import segarkan_data

_PETUNJUK_KONEKSI = """
1. Pastikan PostgreSQL sudah terpasang dan menyala.
2. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi kata sandi
   PostgreSQL kamu di situ.
3. Muat ulang halaman ini.
"""


def pastikan_data_siap() -> None:
    """Hentikan halaman dengan petunjuk perbaikan bila data belum bisa dibaca."""
    try:
        with st.spinner("Memuat data terbaru…"):
            segarkan_data()
    except psycopg.OperationalError as galat:
        st.error(f"PostgreSQL tidak bisa dihubungi: {galat}")
        st.markdown(_PETUNJUK_KONEKSI)
        st.stop()
