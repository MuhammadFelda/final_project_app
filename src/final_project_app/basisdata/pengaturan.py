"""Alamat dan kata sandi PostgreSQL, dibaca dari .streamlit/secrets.toml."""

import os
from typing import Any

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def pengaturan() -> dict[str, Any]:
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
