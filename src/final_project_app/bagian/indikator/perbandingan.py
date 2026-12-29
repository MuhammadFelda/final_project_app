"""Hasil perbandingan satu indikator di beberapa unit."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app.domain.capaian import CapaianUnit
from final_project_app.domain.indikator import Indikator
from final_project_app.domain.unit import Unit
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.skala import batang_unit, legenda_status
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.umum import callout, lencana_status
from final_project_app.publikasi_hki.data import ambil_periode
from final_project_app.util.format import format_angka, format_persen


def hasil_perbandingan(
    indikator: Indikator, perbandingan: Sequence[CapaianUnit], departemen: Unit | None
) -> None:
    """`departemen` terisi saat membandingkan program studi di satu departemen."""
    tingkat = "program studi" if departemen else "departemen"
    akhiran = f" · {departemen.kode}" if departemen else ""

    tampil(_kesimpulan(indikator, perbandingan, departemen))
    with st.container(key="kartu-bayangan-perbandingan"):
        tampil(
            Markup(
                '<header class="deret renggang"><h2 class="t-h3">Proyeksi 2029 per {} · {}{}</h2>'
                "{}</header>"
            ).format(
                tingkat,
                indikator.kode,
                akhiran,
                legenda_status(),
            )
        )
        tampil(batang_unit(perbandingan, indikator.target))
    tampil(teks(f"Rincian per {tingkat}", "t-h2", "h2"))
    kolom = _kolom("Program studi" if departemen else "Departemen", ambil_periode().akhir)
    tampil(tabel(kolom, perbandingan))
    tampil(
        teks(
            "AR9 (research group) hanya dihitung di tingkat institusi, sehingga tidak dibandingkan "
            "antar unit. Unit dengan sedikit dosen punya rentang keyakinan lebar.",
            "t-kecil redup",
        )
    )


def _kesimpulan(
    indikator: Indikator, perbandingan: Sequence[CapaianUnit], departemen: Unit | None
) -> Markup:
    kode = indikator.kode
    tercapai = [baris for baris in perbandingan if baris.capaian.tercapai]
    terjauh = perbandingan[-1]
    jarak = (
        f"{terjauh.unit.nama} paling jauh "
        f"({format_persen(terjauh.capaian.ketercapaian, 1)} dari target)."
    )
    if departemen:
        return callout(
            f"{len(tercapai)} dari {len(perbandingan)} prodi {departemen.kode} diproyeksikan "
            f"mencapai target {kode}",
            f"{jarak} Angka prodi dengan sedikit dosen mudah berubah, jadi baca bersama jumlah "
            "dosen aktifnya.",
        )
    if len(tercapai) == 1:
        judul = f"Hanya {tercapai[0].unit.nama} yang diproyeksikan mencapai target {kode}"
    else:
        judul = (
            f"{len(tercapai)} dari {len(perbandingan)} departemen diproyeksikan mencapai target "
            f"{kode}"
        )
    return callout(judul, jarak)


def _ketercapaian(baris: CapaianUnit) -> Markup:
    return Markup('<span class="{}">{}</span>').format(
        "hijau" if baris.capaian.tercapai else "merah",
        format_persen(baris.capaian.ketercapaian, 1),
    )


def _kolom(judul_unit: str, tahun: int) -> list[Kolom]:
    return [
        Kolom(judul_unit, 328, lambda b: b.unit.nama),
        Kolom(f"Dosen aktif {tahun}", 140, lambda b: format_angka(b.dosen_aktif), rata="kanan"),
        Kolom(
            f"Nilai {tahun}",
            120,
            lambda b: format_persen(b.capaian.deret.historis[-1].nilai),
            rata="kanan",
        ),
        Kolom("Proyeksi 2029", 130, lambda b: format_persen(b.capaian.proyeksi), rata="kanan"),
        Kolom("Ketercapaian", 130, _ketercapaian, rata="kanan"),
        Kolom(
            "Status",
            190,
            lambda b: lencana_status(b.capaian.status),
            kelas="sel-lencana",
            jarak_kiri=24,
        ),
    ]
