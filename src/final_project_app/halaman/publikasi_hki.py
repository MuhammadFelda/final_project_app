"""Halaman Publikasi & HKI dengan tiga tab."""

import streamlit as st

from final_project_app.bagian.publikasi_hki import hki, publikasi, research_group
from final_project_app.domain.unit import Unit
from final_project_app.kerangka.unit import lingkup_unit, unit_terpilih
from final_project_app.komponen.pilihan import tab_halaman
from final_project_app.komponen.umum import kepala_halaman


@st.fragment
def isi_tab(unit: Unit) -> None:
    """Dijalankan sendiri saat saringan berubah, jadi bagian lain halaman tidak dimuat ulang."""
    tab_halaman(
        {
            "Publikasi": lambda: publikasi.tampilkan(unit),
            "HKI": lambda: hki.tampilkan(unit),
            "Research group": research_group.tampilkan,
        }
    )


lingkup_unit()
kepala_halaman(
    "Publikasi & HKI",
    "Ringkasan, tren, dan daftar publikasi, HKI, serta research group yang menjadi dasar indikator "
    "RIPI.",
)
isi_tab(unit_terpilih())
