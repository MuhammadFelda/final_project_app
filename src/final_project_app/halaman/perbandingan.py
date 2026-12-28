"""Halaman Perbandingan unit: satu indikator di semua departemen atau program studi."""

import streamlit as st

from final_project_app.bagian.indikator.perbandingan import hasil_perbandingan
from final_project_app.bagian.indikator.pilihan import (
    indikator_terpilih,
    pilih_indikator,
    pilih_sumber_indikator,
)
from final_project_app.data.indikator import ambil_perbandingan
from final_project_app.domain.unit import KODE_INSTITUSI, cari_unit, unit_anak
from final_project_app.komponen.html import tampil
from final_project_app.komponen.pilihan import pilihan_di_alamat
from final_project_app.komponen.umum import callout, kepala_halaman

KUNCI_INDUK = "induk"
KUNCI_TINGKAT = "tingkat"
PER_PRODI = "Program studi"
DEPARTEMEN_AWAL = "DTIK"

indikator = indikator_terpilih()
induk = cari_unit(st.query_params.get(KUNCI_INDUK)) or cari_unit(DEPARTEMEN_AWAL)
# Nilai tab sudah ada di session_state sebelum tabnya digambar, tetapi belum saat pertama dibuka.
tingkat = st.session_state.get(KUNCI_TINGKAT, st.query_params.get(KUNCI_TINGKAT))
departemen = induk if tingkat == PER_PRODI else None

kepala_halaman(
    "Perbandingan unit",
    f"Proyeksi 2029 tiap program studi di {departemen.nama} untuk satu indikator."
    if departemen
    else "Proyeksi 2029 tiap departemen untuk satu indikator. Pilih departemen di bagian Tingkat "
    "program studi untuk melihat prodinya.",
)
pilih_sumber_indikator(indikator)
with st.container(key="pilihan-perbandingan", horizontal=True, vertical_alignment="bottom"):
    pilih_indikator(indikator, lebar=440)
    st.tabs(["Departemen", PER_PRODI], key=KUNCI_TINGKAT, bind="query-params")
    if departemen:
        pilihan_di_alamat(
            "Departemen",
            KUNCI_INDUK,
            [unit.kode for unit in unit_anak(KODE_INSTITUSI)],
            bawaan=DEPARTEMEN_AWAL,
            nama=lambda kode: cari_unit(kode).nama,
        )

perbandingan = ambil_perbandingan(
    unit_anak(induk.kode if departemen else KODE_INSTITUSI), indikator
)
if perbandingan:
    hasil_perbandingan(indikator, perbandingan, departemen)
else:
    tampil(
        callout(
            f"{indikator.kode} tidak dibandingkan antar unit",
            "Indikator ini baru dihitung di tingkat institusi. Pilih indikator lain untuk melihat "
            "perbandingan antar unit.",
            "peringatan",
        )
    )
