"""Petunjuk yang tampil bila PostgreSQL belum siap."""

import streamlit as st

from final_project_app.basisdata.koneksi import periksa


def pastikan_basis_data_siap() -> None:
    """Hentikan halaman dengan petunjuk perbaikan bila data belum bisa dibaca."""
    masalah = periksa()
    if masalah is None:
        return
    st.error(masalah)
    st.markdown(
        """
        1. Pastikan PostgreSQL sudah terpasang dan menyala.
        2. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu isi
           kata sandi PostgreSQL kamu di situ.
        3. Di terminal, jalankan `uv run python -m final_project_app.basisdata.isi_data`.
        4. Muat ulang halaman ini.
        """
    )
    st.stop()
