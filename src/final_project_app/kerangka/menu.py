"""Menu kiri."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil

_MENU = {
    None: [("Beranda", "beranda", rute.BERANDA)],
    "Kegiatan & luaran": [
        ("Kegiatan Penelitian & Pengabdian", "cari", rute.KEGIATAN),
        ("Publikasi & HKI", "buku", rute.PUBLIKASI_HKI),
    ],
    "Capaian indikator": [
        ("Indikator RIPI", "target", rute.INDIKATOR),
        ("Detail & proyeksi", "tren", rute.DETAIL),
        ("Perbandingan unit", "cari", rute.PERBANDINGAN),
    ],
    "Laporan & data": [
        ("Ekspor laporan", "unduh", rute.EKSPOR),
        ("Metode & data", "lampu", rute.METODE),
        ("Kelola data", "kalender", rute.KELOLA_DATA),
    ],
}

_MEREK = Markup(
    '<div class="merek"><span class="merek-logo t-11 tebal">PENS</span>'
    '<div class="tumpuk j2"><span class="t-h3">Dashboard Kinerja</span>'
    '<span class="t-kecil">Penelitian, Publikasi &amp; HKI · PENS</span></div></div>'
)
_KAKI = Markup(
    '<p class="t-kecil">Sumber data: SINTA &amp; P3M PENS<br>'
    "Proyek Akhir D4 Teknik Informatika 2026</p>"
)


def menu_kiri(aktif: rute.Rute) -> None:
    # Halaman tinjau SK adalah bagian dari Kelola data.
    aktif = rute.KELOLA_DATA if aktif == rute.TINJAU_SK else aktif
    with st.sidebar:
        tampil(_MEREK)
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
