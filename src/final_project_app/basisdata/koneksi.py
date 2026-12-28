"""Membaca data dari PostgreSQL."""

from collections.abc import Mapping
from typing import Any

import psycopg
import streamlit as st
from psycopg.rows import dict_row

from final_project_app.basisdata.pengaturan import pengaturan

LAMA_SIMPAN = "10m"
"""Hasil kueri disimpan sebentar supaya halaman tidak membaca basis data setiap kali diklik."""


@st.cache_data(ttl=LAMA_SIMPAN, show_spinner=False)
def kueri(sql: str, parameter: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
    """Jalankan SELECT dan kembalikan baris-barisnya sebagai dict."""
    with psycopg.connect(**pengaturan(), connect_timeout=5, row_factory=dict_row) as koneksi:
        return koneksi.execute(sql, parameter).fetchall()


def periksa() -> str | None:
    """Penjelasan masalah bila basis data belum siap, atau `None` bila siap."""
    try:
        kueri("SELECT 1 FROM ketercapaian LIMIT 1")
    except psycopg.errors.UndefinedTable:
        return "Basis data sudah tersambung, tetapi tabelnya belum dibuat."
    except psycopg.OperationalError as galat:
        return f"PostgreSQL tidak bisa dihubungi: {galat}"
    return None
