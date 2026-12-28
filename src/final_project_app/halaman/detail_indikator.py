"""Halaman Detail & proyeksi untuk satu indikator."""

import streamlit as st

from final_project_app.bagian.indikator.pilihan import (
    indikator_terpilih,
    pilih_indikator,
    pilih_sumber_indikator,
)
from final_project_app.bagian.indikator.proyeksi import (
    cara_membaca,
    kartu_grafik,
    kpi_proyeksi,
    ringkasan_proyeksi,
    tabel_detail,
)
from final_project_app.data.indikator import ambil_capaian, ambil_narasi
from final_project_app.domain.indikator import Sumber
from final_project_app.kerangka.unit import lingkup_unit, unit_terpilih
from final_project_app.komponen.html import tampil
from final_project_app.komponen.pesan import UNDUH_EXCEL
from final_project_app.komponen.tombol import tombol_unduh
from final_project_app.komponen.umum import callout, kepala_halaman

lingkup_unit()
unit = unit_terpilih()
indikator = indikator_terpilih()
capaian = ambil_capaian(unit, indikator)
narasi = ambil_narasi(unit, indikator)
dari_kegiatan = indikator.sumber == Sumber.PENELITIAN_PENGABDIAN

kepala_halaman(
    "Detail & proyeksi",
    "Tren historis, garis regresi, rentang keyakinan, dan proyeksi per tahun untuk satu indikator.",
)
pilih_sumber_indikator(indikator)
with st.container(key="pilihan-detail", horizontal=True, vertical_alignment="bottom"):
    pilih_indikator(indikator, lebar=540)
    if dari_kegiatan:
        tombol_unduh("Unduh Excel", "excel", UNDUH_EXCEL, ikon="unduh")

if capaian.tersedia:
    ringkasan_proyeksi(capaian, narasi)
    kpi_proyeksi(capaian, narasi)
    kartu_grafik(unit, capaian, narasi)
    if not dari_kegiatan:
        tabel_detail(capaian)
        cara_membaca()
else:
    tampil(
        callout(
            f"Angka {indikator.kode} belum tersedia untuk unit ini",
            'Pilih "Semua (institusi)" untuk melihat capaian tingkat institusi.',
            "peringatan",
        )
    )
