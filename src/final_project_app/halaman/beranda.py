"""Halaman Beranda: alur dari kegiatan, ke luaran, lalu ke capaian indikator."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.proyeksi_beranda import kartu_proyeksi
from final_project_app.data.beranda import ambil_beranda
from final_project_app.domain.beranda import Tahap
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.kegiatan import DataKegiatan
from final_project_app.grafik.tahunan import grafik_tahunan
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.umum import callout, kepala_halaman, legenda
from final_project_app.publikasi_hki.data import ambil_periode
from final_project_app.util.format import format_angka
from final_project_app.warna import AMBER, BIRU, BIRU_MUDA, COKELAT


def alur_tahap(daftar: Sequence[Tahap]) -> None:
    with st.container(key="alur-tahap", horizontal=True, wrap=False):
        for nomor, tahap in enumerate(daftar):
            if nomor:
                tampil(teks("→", "panah-tahap t-22 tebal redup"), lebar="content")
            kartu_tahap(tahap)


def kartu_tahap(tahap: Tahap) -> None:
    with st.container(key=f"kartu-tahap-{tahap.id}", height="stretch"):
        metrik = gabung(
            Markup(
                '<div class="metrik"><span class="t-12 sedang redup">{}</span>'
                '<span class="t-26 tebal">{}</span></div>'
            ).format(label, nilai)
            for label, nilai in tahap.metrik
        )
        tampil(
            Markup(
                '<div class="tumpuk j12"><h2 class="deret j8">'
                '<span class="label-tahap label-{} t-11 tebal">{}</span>'
                '<span class="t-15 tebal">{}</span></h2>'
                '<div class="baris-metrik">{}</div><p class="t-12 redup">{}</p></div>'
            ).format(tahap.id, tahap.label, tahap.judul, metrik, tahap.catatan)
        )
        with st.container(key=f"tautan-tahap-{tahap.id}", horizontal=True):
            st.page_link(tahap.halaman, label=f"{tahap.tautan}  →", query_params=parameter_unit())
            tampil(teks(tahap.modul, "t-11 redup"), lebar="content")


def catatan_grafik(kegiatan: DataKegiatan) -> str:
    if not kegiatan.per_tahun:
        return (
            "Menampilkan jumlah aktual yang tercatat per tahun untuk Publikasi dan HKI "
            f"({ambil_periode().historis})."
        )
    return (
        "Menampilkan jumlah aktual yang tercatat per tahun: Penelitian dan Pengabdian "
        f"({kegiatan.periode.historis}) serta Publikasi dan HKI ({ambil_periode().historis})."
    )


data = ambil_beranda()

kepala_halaman("Beranda", "Institusi · Politeknik Elektronika Negeri Surabaya")
tampil(
    callout(
        "Dari kegiatan, ke luaran, ke capaian",
        f"Dosen PENS menjalankan {format_angka(data.kegiatan.total)} kegiatan penelitian & "
        f"pengabdian, menghasilkan {format_angka(data.jumlah_publikasi)} publikasi dan "
        f"{format_angka(data.jumlah_hki)} HKI. Dari {data.jumlah_indikator} indikator RIPI, "
        f"{sum(data.tercapai.values())} diproyeksikan tercapai pada 2029: "
        + " dan ".join(f"{data.tercapai.get(sumber, 0)} dari {sumber}" for sumber in Sumber)
        + ".",
        "info-tegas",
    )
)
alur_tahap(data.tahap)
kartu_proyeksi(data.capaian)

with st.container(key="kartu-tahunan"):
    tampil(
        Markup(
            '<header class="deret renggang"><h2 class="t-16 tebal">'
            "Kegiatan dan luaran per tahun</h2>{}</header>"
        ).format(
            legenda(
                [
                    ("Penelitian", BIRU),
                    ("Pengabdian", BIRU_MUDA),
                    ("Publikasi", AMBER),
                    ("HKI", COKELAT),
                ]
            )
        )
    )
    grafik_tahunan(data.tren)
    tampil(teks(catatan_grafik(data.kegiatan), "t-12 redup"))
