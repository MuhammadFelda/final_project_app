"""Halaman Beranda: alur dari kegiatan, ke luaran, lalu ke capaian indikator."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.data.beranda import ambil_beranda
from final_project_app.domain.beranda import StatusIndikator, Tahap
from final_project_app.domain.indikator import Sumber
from final_project_app.grafik.tahunan import grafik_tahunan
from final_project_app.kerangka.unit import lingkup_unit, parameter_unit
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.umum import callout, kepala_halaman, legenda, tanda
from final_project_app.util.format import format_angka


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
                '<div class="metrik"><span class="t-12 sedang redup" title="{0}">{0}</span>'
                '<span class="t-26 tebal">{1}</span></div>'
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


def daftar_indikator(
    nama: str, judul: str, daftar: Sequence[StatusIndikator], label_tautan: str, tujuan: str
) -> None:
    with st.container(key=f"kartu-daftar-{nama}", height="stretch"):
        baris = gabung(
            Markup(
                '<li><span class="kode t-12 tebal biru">{}</span>'
                '<span class="nama t-13 sedang" title="{}">{}</span>'
                '<span class="hasil hasil-{} t-11 tebal">{}{}</span></li>'
            ).format(
                item.kode,
                item.nama,
                item.nama,
                "tercapai" if item.tercapai else "belum",
                tanda(item.tercapai),
                item.keterangan,
            )
            for item in daftar
        )
        tampil(
            Markup('<h2 class="t-15 tebal">{}</h2><ul class="daftar-indikator">{}</ul>').format(
                judul, baris
            )
        )
        with st.container(key=f"tautan-daftar-{nama}"):
            st.page_link(tujuan, label=label_tautan, query_params=parameter_unit())


data = ambil_beranda()

lingkup_unit()
kepala_halaman("Beranda", "Institusi · Politeknik Elektronika Negeri Surabaya")
tampil(
    callout(
        "Dari kegiatan, ke luaran, ke capaian",
        f"Dosen PENS menjalankan {format_angka(data.jumlah_kegiatan)} kegiatan penelitian & "
        f"pengabdian, menghasilkan {format_angka(data.jumlah_publikasi)} publikasi dan "
        f"{format_angka(data.jumlah_hki)} HKI. Dari {data.jumlah_indikator} indikator RIPI, "
        f"{sum(data.tercapai.values())} diproyeksikan tercapai pada 2029: "
        + " dan ".join(f"{data.tercapai.get(sumber, 0)} dari {sumber}" for sumber in Sumber)
        + ".",
        "info-tegas",
    )
)
alur_tahap(data.tahap)

with st.container(key="kartu-tahunan"):
    tampil(
        Markup(
            '<header class="deret renggang"><h2 class="t-16 tebal">'
            "Kegiatan dan luaran per tahun</h2>{}</header>"
        ).format(
            legenda(
                [
                    ("Kegiatan Penelitian & Pengabdian", "grafik-biru"),
                    ("Publikasi", "grafik-amber"),
                    ("HKI", "grafik-abu"),
                ],
                "kotak",
            )
        )
    )
    grafik_tahunan(data.tren)
    tampil(
        teks(
            "Kegiatan Penelitian & Pengabdian mencakup 2021–2026 (2026 bisa belum lengkap); "
            "publikasi dan HKI 2020–2025.",
            "t-12 redup",
        )
    )

with st.container(key="dua-daftar", horizontal=True, wrap=False):
    daftar_indikator(
        "publikasi",
        "Indikator RIPI · Publikasi & HKI · proyeksi 2029",
        data.publikasi_hki,
        "Detail & proyeksi  →",
        rute.DETAIL.berkas,
    )
    daftar_indikator(
        "penelitian",
        "Indikator RIPI · Penelitian & Pengabdian · proyeksi 2029",
        data.penelitian_pengabdian,
        "Lihat di Indikator RIPI →",
        rute.INDIKATOR.berkas,
    )
