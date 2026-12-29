"""Halaman Indikator RIPI: capaian dan proyeksi 12 indikator untuk satu unit."""

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.indikator.pilihan import (
    SEMUA_SUMBER,
    pilih_sumber,
    sumber_terpilih,
)
from final_project_app.bagian.indikator.ringkasan import (
    bar_data_dasar,
    petak_indikator,
    ringkasan_capaian,
    susun_kpi,
    tabel_ringkasan,
)
from final_project_app.data.indikator import ambil_semua_capaian
from final_project_app.data.kegiatan import ambil_kegiatan
from final_project_app.domain.capaian import Status
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.unit import Unit
from final_project_app.kerangka.unit import lingkup_unit, unit_terpilih
from final_project_app.komponen.html import tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.umum import baris_kpi, callout, legenda
from final_project_app.publikasi_hki.data import ambil_data_dasar, ambil_periode
from final_project_app.warna import ABU, AMBER, BIRU

KUNCI_PERHATIAN = "hanya-perhatian"


def lihat_perhatian() -> None:
    """Hanya menampilkan indikator yang belum tercapai pada sumber yang sedang dipilih."""
    st.session_state[KUNCI_PERHATIAN] = True


def batalkan_perhatian() -> None:
    st.session_state[KUNCI_PERHATIAN] = False


def catatan_sumber(unit: Unit) -> Markup:
    periode_kegiatan = ambil_kegiatan().periode.historis
    if unit.jenjang == "institusi":
        return callout(
            "Sumber data Penelitian & Pengabdian",
            "AR1, AR5–AR8, dan AR10 dihitung dari kegiatan penelitian dan pengabdian "
            f"{periode_kegiatan} (data institusi). Proyeksi 2029 mengikuti tren tahunan, sama "
            "seperti indikator lain.",
        )
    return callout(
        "Indikator Penelitian & Pengabdian belum tersedia per departemen",
        "Modul Penelitian & Pengabdian baru menghitung angka tingkat institusi. Pilih "
        f'"Semua (institusi)" untuk melihat capaian {periode_kegiatan}.',
        "peringatan",
    )


OPSI_SUMBER = [SEMUA_SUMBER, *Sumber]

lingkup_unit()
unit = unit_terpilih()
sumber_aktif = sumber_terpilih(OPSI_SUMBER)
capaian = ambil_semua_capaian(unit)
capaian_sumber = [item for item in capaian if sumber_aktif in (SEMUA_SUMBER, item.indikator.sumber)]
data_dasar = ambil_data_dasar(unit)
periode = ambil_periode()
keterangan = [
    (f"Historis {periode.historis}", BIRU),
    (f"Proyeksi {periode.proyeksi}", AMBER),
    ("Target", ABU),
]

ringkasan_capaian(unit, capaian_sumber, lihat_perhatian, sumber=sumber_aktif)
baris_kpi(susun_kpi(unit, capaian_sumber, data_dasar, sumber=sumber_aktif))
tampil(
    Markup(
        '<div class="deret renggang"><h2 class="t-h2">Indikator RIPI · capaian dan proyeksi</h2>'
        "{}</div>"
    ).format(legenda(keterangan, "garis"))
)

with st.container(key="kartu-indikator"):
    sumber = pilih_sumber(OPSI_SUMBER, batalkan_perhatian)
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
    f"Nilai {periode.akhir}, proyeksi 2029, ketercapaian",
    "ringkasan",
    judul_terbuka="Sembunyikan tabel ringkasan lengkap",
):
    tabel_ringkasan(capaian)
bar_data_dasar(data_dasar)
