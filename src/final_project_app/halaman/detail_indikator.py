"""Halaman Detail & proyeksi untuk satu indikator."""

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
from final_project_app.komponen.umum import callout, kepala_halaman
from final_project_app.publikasi_hki.data import ambil_periode

lingkup_unit()
unit = unit_terpilih()
indikator = indikator_terpilih()
capaian = ambil_capaian(unit, indikator)
narasi = ambil_narasi(unit, indikator)

kepala_halaman(
    "Detail & proyeksi",
    "Tren historis, garis regresi, rentang keyakinan, dan proyeksi per tahun untuk satu indikator.",
)
pilih_sumber_indikator(indikator)
pilih_indikator(indikator, lebar=540)

if capaian.tersedia:
    ringkasan_proyeksi(capaian, narasi)
    kpi_proyeksi(capaian)
    kartu_grafik(unit, capaian, narasi)
    if indikator.sumber == Sumber.PUBLIKASI_HKI:
        tabel_detail(capaian)
        cara_membaca(ambil_periode())
else:
    tampil(
        callout(
            f"Angka {indikator.kode} belum tersedia untuk unit ini",
            'Pilih "Semua (institusi)" untuk melihat capaian tingkat institusi.',
            "peringatan",
        )
    )
