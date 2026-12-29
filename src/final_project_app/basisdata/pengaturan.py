"""Alamat dan kata sandi PostgreSQL, dibaca dari .streamlit/secrets.toml."""

import os
from typing import Any

import psycopg
import streamlit as st
from psycopg import sql
from streamlit.errors import StreamlitSecretNotFoundError

BATAS_WAKTU = 5
"""Berapa detik menunggu PostgreSQL menjawab."""


def sambungkan(**pilihan) -> psycopg.Connection:
    """Koneksi baru ke basis data dashboard. Basis datanya dibuat dulu bila belum ada."""
    tujuan = {**_pengaturan(), "connect_timeout": BATAS_WAKTU}
    _buat_basis_data(tujuan)
    return psycopg.connect(**tujuan, **pilihan)


def _pengaturan() -> dict[str, Any]:
    """Isi bagian [postgres] di secrets.toml.

    Tanpa file itu, dipakai variabel PGHOST, PGUSER, dan PGPASSWORD. Tes memakai
    DASHBOARD_DBNAME supaya tidak menyentuh basis data yang dipakai dashboard.
    """
    try:
        hasil = dict(st.secrets.get("postgres", {}))
    except StreamlitSecretNotFoundError:
        hasil = {}
    if nama := os.environ.get("DASHBOARD_DBNAME"):
        hasil["dbname"] = nama
    return {"dbname": "dashboard_pens", **hasil}


def _buat_basis_data(tujuan: dict[str, Any]) -> None:
    nama = tujuan["dbname"]
    with psycopg.connect(**{**tujuan, "dbname": "postgres"}, autocommit=True) as koneksi:
        ada = koneksi.execute("SELECT 1 FROM pg_database WHERE datname = %s", [nama]).fetchone()
        if not ada:
            koneksi.execute(
                sql.SQL("CREATE DATABASE {} ENCODING 'UTF8' TEMPLATE template0").format(
                    sql.Identifier(nama)
                )
            )
