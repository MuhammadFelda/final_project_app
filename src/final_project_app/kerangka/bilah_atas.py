"""Bilah atas: jalur halaman, tanggal data, dan menu pengguna."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil
from final_project_app.komponen.ikon import ikon
from final_project_app.publikasi_hki.data import ambil_tanggal_data
from final_project_app.util.format import format_tanggal
from final_project_app.warna import PRIMER


def bilah_atas(aktif: rute.Rute) -> None:
    with st.container(key="bilah-atas", horizontal=True, vertical_alignment="center", wrap=False):
        st.page_link(rute.BERANDA.berkas, label="Beranda", query_params=parameter_unit())
        tampil(
            Markup(
                '<div class="jalur"><span class="t-kecil redup">/</span>'
                '<span class="t-body semi">{}</span></div>'
            ).format(aktif.jalur)
        )
        tampil(
            Markup('<span class="tanggal-data t-kecil">{}Data per {}</span>').format(
                ikon("kalender", 16, PRIMER), format_tanggal(ambil_tanggal_data())
            ),
            lebar="content",
        )
        _menu_pengguna()


def _menu_pengguna() -> None:
    with st.popover("Staf P3M", key="menu-pengguna"), st.container(key="isi-menu-pengguna"):
        tampil(
            Markup(
                '<p class="t-15 semi">Staf P3M</p><p class="t-13 redup">Melihat semua halaman, '
                "menambah dan mengubah kegiatan, memetakan skema, dan memperbarui data.</p><hr>"
            )
        )
        st.page_link(rute.MASUK.berkas, label="Keluar", width="stretch")
