"""Halaman Publikasi & HKI dengan tiga tab yang memakai saringan yang sama."""

import streamlit as st

from final_project_app.bagian.publikasi_hki import hki, publikasi, research_group
from final_project_app.data.indikator import ambil_data_dasar
from final_project_app.domain.luaran import TAHUN_AKHIR, TAHUN_AWAL, FilterLuaran
from final_project_app.domain.unit import INSTITUSI
from final_project_app.kerangka.unit import lingkup_unit
from final_project_app.komponen.pilihan import tab_halaman
from final_project_app.komponen.umum import kepala_halaman
from final_project_app.util.format import format_angka


def saringan_luaran() -> FilterLuaran:
    with st.container(key="saringan-luaran", horizontal=True, vertical_alignment="bottom"):
        awal, akhir = st.session_state.get("rentang-tahun", (TAHUN_AWAL, TAHUN_AKHIR))
        rentang = st.slider(
            f"Rentang tahun: {awal} – {akhir}",
            TAHUN_AWAL,
            TAHUN_AKHIR,
            (TAHUN_AWAL, TAHUN_AKHIR),
            key="rentang-tahun",
            width=360,
        )
        kata_kunci = st.text_input(
            "Cari judul, penulis, atau terbitan", key="cari-luaran", placeholder="Cari…", live=True
        )
    return FilterLuaran(kata_kunci, *rentang)


lingkup_unit()
kepala_halaman(
    "Publikasi & HKI",
    "Luaran publikasi dan HKI yang menjadi dasar indikator RIPI, serta research group. "
    "Bisa dicari, disaring, dan diunduh.",
)
saringan = saringan_luaran()
jumlah = ambil_data_dasar(INSTITUSI)
tab_halaman(
    {
        f"Publikasi ({format_angka(jumlah.publikasi)})": lambda: publikasi.tampilkan(saringan),
        f"HKI ({format_angka(jumlah.hki)})": lambda: hki.tampilkan(saringan),
        f"Research group ({jumlah.research_group})": lambda: research_group.tampilkan(saringan),
    }
)
