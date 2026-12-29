"""Memasang CSS dashboard ke halaman Streamlit."""

from functools import cache
from pathlib import Path

import streamlit as st

from final_project_app.komponen.ikon import variabel_css

FOLDER = Path(__file__).parent
BERKAS = ("token.css", "kerangka.css", "widget.css", "komponen.css", "halaman.css")


@cache
def _semua_css() -> str:
    isi = [variabel_css(), *((FOLDER / nama).read_text(encoding="utf-8") for nama in BERKAS)]
    return "\n".join(isi)


def pasang_gaya() -> None:
    st.html(f"<style>{_semua_css()}</style>")
