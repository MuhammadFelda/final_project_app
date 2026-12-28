"""Halaman Kelola data untuk staf P3M."""

import streamlit as st

from final_project_app.bagian.kelola_data import dokumen_sk, dosen, indikator, research_group, skema
from final_project_app.komponen.pilihan import KUNCI_TAB, tab_halaman
from final_project_app.komponen.umum import kepala_halaman

TAB = {
    "Data indikator": indikator.tampilkan,
    "Dosen & prodi": dosen.tampilkan,
    "Research group": research_group.tampilkan,
    "Skema & penanda": skema.tampilkan,
    "Dokumen SK": dokumen_sk.tampilkan,
}
TAB_PERTAMA = next(iter(TAB))

terbuka = st.session_state.get(KUNCI_TAB) or st.query_params.get(KUNCI_TAB, TAB_PERTAMA)
awalan = "Data indikator, dosen" if terbuka == TAB_PERTAMA else "Data dosen"
kepala_halaman(
    "Kelola data", f"{awalan}, riwayat program studi, research group, skema, dan dokumen SK."
)
with st.container(key="tab-rapat"):
    tab_halaman(TAB)
