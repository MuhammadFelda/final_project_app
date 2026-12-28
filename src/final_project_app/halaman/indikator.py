"""Halaman Indikator RIPI: capaian dan proyeksi 12 indikator untuk satu unit."""

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.indikator.pilihan import SEMUA_SUMBER, pilih_sumber
from final_project_app.bagian.indikator.ringkasan import (
    bar_data_dasar,
    petak_indikator,
    ringkasan_capaian,
    susun_kpi,
    tabel_ringkasan,
)
from final_project_app.data.indikator import ambil_data_dasar, ambil_semua_capaian
from final_project_app.domain.capaian import Status
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.unit import Unit
from final_project_app.kerangka.unit import lingkup_unit, unit_terpilih
from final_project_app.komponen.html import tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.umum import baris_kpi, callout, legenda

KUNCI_SUMBER = "sumber-data"
KUNCI_PERHATIAN = "hanya-perhatian"
LEGENDA = [
    ("Historis 2020–2025", "grafik-biru"),
    ("Proyeksi 2026–2029", "grafik-amber"),
    ("Target", "grafik-abu"),
]


def lihat_perhatian() -> None:
    """Hanya menampilkan indikator yang belum tercapai, dari semua sumber."""
    st.session_state[KUNCI_SUMBER] = SEMUA_SUMBER
    st.session_state[KUNCI_PERHATIAN] = True


def batalkan_perhatian() -> None:
    st.session_state[KUNCI_PERHATIAN] = False


def catatan_sumber(unit: Unit) -> Markup:
    if unit.jenjang == "institusi":
        return callout(
            "Sumber data Penelitian & Pengabdian",
            "AR1, AR5–AR8, dan AR10 dihitung dari kegiatan penelitian dan pengabdian 2021–2026 "
            "(data institusi). Proyeksi 2029 mengikuti tren tahunan, sama seperti indikator lain.",
        )
    return callout(
        "Indikator Penelitian & Pengabdian belum tersedia per departemen",
        "Modul Penelitian & Pengabdian baru menghitung angka tingkat institusi. Pilih "
        '"Semua (institusi)" untuk melihat capaian 2021–2026.',
        "peringatan",
    )


lingkup_unit()
unit = unit_terpilih()
capaian = ambil_semua_capaian(unit)
tersedia = [item for item in capaian if item.tersedia]
data_dasar = ambil_data_dasar(unit)

ringkasan_capaian(unit, tersedia, lihat_perhatian)
baris_kpi(susun_kpi(unit, tersedia, data_dasar))
tampil(
    Markup(
        '<div class="deret renggang"><h2 class="t-h2">Indikator RIPI · capaian dan proyeksi</h2>'
        "{}</div>"
    ).format(legenda(LEGENDA))
)

with st.container(key="kartu-indikator"):
    st.session_state.setdefault(KUNCI_SUMBER, SEMUA_SUMBER)
    sumber = pilih_sumber(
        "Sumber data", [SEMUA_SUMBER, *Sumber], KUNCI_SUMBER, on_change=batalkan_perhatian
    )
    tampil(catatan_sumber(unit))
    hanya_perhatian = st.session_state.get(KUNCI_PERHATIAN, False)
    petak_indikator(
        [
            item
            for item in capaian
            if sumber in (SEMUA_SUMBER, item.indikator.sumber)
            and (not hanya_perhatian or item.status == Status.TIDAK_TERCAPAI)
        ]
    )

with expander(
    "Lihat tabel ringkasan lengkap",
    "Nilai 2025, proyeksi 2029, ketercapaian",
    "ringkasan",
    judul_terbuka="Sembunyikan tabel ringkasan lengkap",
):
    tabel_ringkasan(capaian)
bar_data_dasar(data_dasar)
