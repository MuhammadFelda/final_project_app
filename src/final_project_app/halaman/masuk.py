"""Halaman masuk. Versi demo: belum ada pemeriksaan kata sandi."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tombol import tombol_formulir
from final_project_app.komponen.umum import logo_pens

with st.container(key="isian-kecil-masuk"), st.form("masuk", border=False):
    tampil(
        Markup(
            '<div class="merek-masuk">{}<div class="tumpuk j2">'
            '<p class="t-14 semi">Dashboard Kinerja Penelitian, Pengabdian, Publikasi &amp; HKI</p>'
            '<p class="t-12 redup">Politeknik Elektronika Negeri Surabaya</p></div></div>'
        ).format(logo_pens())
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
        placeholder="Masukkan kata sandi",
        autocomplete="current-password",
    )
    if tombol_formulir("Masuk", "masuk", width="stretch"):
        st.switch_page(rute.BERANDA.berkas)
    tampil(teks("Gunakan kata sandi staf P3M untuk mengakses dashboard.", "t-12 redup"))
