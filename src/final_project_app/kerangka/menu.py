"""Menu kiri. Bisa diciutkan menjadi deretan ikon supaya isi halaman lebih lebar."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil
from final_project_app.komponen.umum import logo_pens

_MENU = {
    None: [("Beranda", "beranda", rute.BERANDA)],
    "Kegiatan & luaran": [
        ("Kegiatan Penelitian & Pengabdian", "daftar", rute.KEGIATAN),
        ("Publikasi & HKI", "buku", rute.PUBLIKASI_HKI),
    ],
    "Capaian indikator": [
        ("Indikator RIPI", "target", rute.INDIKATOR),
        ("Detail & proyeksi", "tren", rute.DETAIL),
        ("Perbandingan unit", "banding", rute.PERBANDINGAN),
    ],
    "Data": [
        ("Metode & data", "lampu", rute.METODE),
        ("Kelola data", "kalender", rute.KELOLA_DATA),
    ],
}

_CIUT = "menu_ciut"

_MEREK = Markup(
    '<div class="merek {}">{}'
    '<div class="tumpuk j2"><span class="t-h3">Dashboard Kinerja</span>'
    '<span class="t-kecil">Penelitian, Pengabdian, Publikasi &amp; HKI · PENS</span></div></div>'
)
_KAKI = Markup('<p class="t-kecil">© 2026 Dashboard Kinerja PENS</p>')


def _ubah_lebar() -> None:
    st.session_state[_CIUT] = not st.session_state.get(_CIUT, False)


def menu_kiri(aktif: rute.Rute) -> None:
    # Halaman tinjau SK adalah bagian dari Kelola data.
    aktif = rute.KELOLA_DATA if aktif == rute.TINJAU_SK else aktif
    ciut = st.session_state.get(_CIUT, False)
    with st.sidebar:
        with st.container(key="menu-kepala", horizontal=True, wrap=False):
            tampil(_MEREK.format("merek-ciut" if ciut else "", logo_pens()))
            st.button(
                "Lebarkan menu" if ciut else "Ciutkan menu", key="lebar-menu", on_click=_ubah_lebar
            )
        for nomor, (judul, isi) in enumerate(_MENU.items()):
            with st.container(key=f"menu-grup-{nomor}"):
                if judul:
                    tampil(Markup('<p class="menu-judul t-label">{}</p>').format(judul))
                for label, nama_ikon, tujuan in isi:
                    keadaan = "aktif" if tujuan == aktif else "biasa"
                    with st.container(key=f"menu-{keadaan}-ikon-{nama_ikon}-{tujuan.alamat}"):
                        st.page_link(
                            tujuan.berkas,
                            label=label,
                            width="stretch",
                            query_params=parameter_unit(),
                        )
        with st.container(key="menu-kaki"):
            tampil(_KAKI)
