"""Membaca data dari PostgreSQL."""

from collections.abc import Mapping
from threading import Lock
from typing import Any

import psycopg
import streamlit as st
from psycopg.rows import dict_row

from final_project_app.basisdata.isi_data import isi_ulang, versi_isi
from final_project_app.basisdata.pengaturan import sambungkan

LAMA_SIMPAN = "1h"
"""Berapa lama hasil bacaan disimpan sebelum diambil ulang dari basis data."""

_giliran = Lock()
"""Mencegah dua pengguna mengisi basis data pada saat yang sama."""


@st.cache_resource(show_spinner=False)
def _koneksi() -> psycopg.Connection:
    """Satu koneksi yang dipakai terus, karena membuka koneksi baru memakan waktu."""
    return sambungkan(autocommit=True, row_factory=dict_row)


def kueri(sql: str, parameter: Mapping[str, Any] | None = None) -> list[dict[str, Any]]:
    """Jalankan SELECT dan kembalikan baris-barisnya sebagai dict."""
    try:
        return _koneksi().execute(sql, parameter).fetchall()
    except psycopg.OperationalError:
        # Koneksi lama terputus, misalnya karena PostgreSQL dinyalakan ulang.
        _koneksi.clear()
        return _koneksi().execute(sql, parameter).fetchall()


def segarkan_data() -> None:
    """Muat CSV ke basis data bila isinya berubah, lalu buang hasil bacaan dari versi lama.

    Dipanggil setiap halaman dibuka, jadi basis data tidak perlu diisi lewat perintah terpisah.
    """
    versi = versi_isi()
    with _giliran:
        if _versi_di_basis_data() != versi:
            isi_ulang()
        if _versi_dibaca() != [versi]:
            st.cache_resource.clear()
            _versi_dibaca().append(versi)


def _versi_di_basis_data() -> str | None:
    try:
        [baris] = kueri("SELECT versi FROM pembaruan")
    except (psycopg.errors.UndefinedTable, psycopg.errors.UndefinedColumn):
        return None  # Basis data baru, atau tabelnya dibuat versi kode yang lama.
    return baris["versi"]


@st.cache_resource(show_spinner=False)
def _versi_dibaca() -> list[str]:
    """Versi data saat hasil bacaan disimpan. Kosong lagi setiap kali simpanannya dibuang."""
    return []
