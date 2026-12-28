"""Halaman masuk. Versi demo: belum ada pemeriksaan kata sandi."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tombol import tombol_formulir

with st.container(key="isian-kecil-masuk"), st.form("masuk", border=False):
    tampil(
        Markup(
            '<div class="merek-masuk"><span class="t-13 tebal">PENS</span><div class="tumpuk j2">'
            '<p class="t-14 semi">Dashboard Kinerja Publikasi &amp; HKI</p>'
            '<p class="t-12 redup">Politeknik Elektronika Negeri Surabaya</p></div></div>'
        )
    )
    tampil(
        Markup(
            '<div class="tumpuk j6"><h1 class="t-22 tebal">Masuk ke Dashboard Kinerja</h1>'
            '<p class="t-14 redup">Khusus P3M (Pusat Penelitian dan Pengabdian Masyarakat). '
            "Dashboard dibuka di tingkat institusi; departemen dan program studi bisa dipilih di "
            "dalamnya.</p></div>"
        )
    )
    st.text_input(
        "Kata sandi staf P3M",
        type="password",
        key="kata-sandi",
        placeholder="••••••••",
        autocomplete="current-password",
    )
    if tombol_formulir("Masuk", "masuk", width="stretch"):
        st.switch_page(rute.BERANDA.berkas)
    tampil(teks("Versi demo: tombol Masuk langsung membuka Beranda.", "t-12 redup"))
