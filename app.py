"""Titik masuk dashboard. Jalankan dengan: uv run streamlit run app.py"""

import streamlit as st

from final_project_app import rute
from final_project_app.gaya import pasang_gaya
from final_project_app.kerangka.basisdata import pastikan_data_siap
from final_project_app.kerangka.bilah_atas import bilah_atas
from final_project_app.kerangka.menu import menu_kiri
from final_project_app.komponen.pesan import tampilkan_pesan_tertunda

st.set_page_config(
    page_title="Dashboard Kinerja PENS", page_icon="static/gambar/logo-pens.png", layout="wide"
)
pasang_gaya()

halaman = {
    st.Page(item.berkas, title=item.judul, url_path=item.alamat, default=item == rute.MASUK): item
    for item in rute.SEMUA_RUTE
}
terpilih = st.navigation(list(halaman), position="hidden")
aktif = halaman[terpilih]

if aktif != rute.MASUK:
    pastikan_data_siap()
    menu_kiri(aktif)
    bilah_atas(aktif)
tampilkan_pesan_tertunda()
terpilih.run()
