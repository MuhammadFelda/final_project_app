"""Hasil perbandingan satu indikator di beberapa unit."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app.domain.capaian import CapaianUnit
from final_project_app.domain.indikator import Indikator
from final_project_app.domain.unit import Unit
from final_project_app.grafik.departemen import grafik_departemen
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.umum import callout, daftar_bar, legenda, lencana_status, tanda
from final_project_app.util.format import format_angka, format_persen

LEBAR_BAR = 638 / 910
"""Panjang bar 100% di Figma adalah 638 dari 910 px lintasan."""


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
                legenda(
                    [
                        ("Proyeksi 2029", "grafik-biru"),
                        (f"Target {indikator.target}%", "grafik-abu"),
                    ]
                ),
            )
        )
        if departemen:
            _bar_prodi(perbandingan, indikator.target)
        else:
            grafik_departemen(perbandingan, indikator.target)
    tampil(teks(f"Rincian per {tingkat}", "t-h2", "h2"))
    tampil(tabel(_kolom("Program studi" if departemen else "Departemen"), perbandingan))
    tampil(
        teks(
            "AR9 (research group) hanya dihitung di tingkat institusi, sehingga tidak dibandingkan "
            "antar unit. Unit dengan dosen sedikit punya rentang keyakinan lebar; baca bersama "
            "tabel.",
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
            f"{jarak} Prodi dengan sedikit dosen punya rentang keyakinan lebar; "
            "baca bersama tabel.",
        )
    if len(tercapai) == 1:
        judul = f"Hanya {tercapai[0].unit.nama} yang diproyeksikan mencapai target {kode}"
    else:
        judul = (
            f"{len(tercapai)} dari {len(perbandingan)} departemen diproyeksikan mencapai target "
            f"{kode}"
        )
    return callout(judul, f"{jarak} Program studinya ada di bagian Tingkat program studi di bawah.")


def _bar_prodi(perbandingan: Sequence[CapaianUnit], target: float) -> None:
    def nilai(baris: CapaianUnit) -> Markup | str:
        teks_nilai = format_persen(baris.capaian.proyeksi)
        if not baris.capaian.tercapai:
            return teks_nilai
        return Markup('<span class="hijau">{}{}</span>').format(tanda(True), teks_nilai)

    tampil(
        daftar_bar(
            [(b.unit.nama, b.capaian.proyeksi / 100, nilai(b)) for b in perbandingan],
            LEBAR_BAR,
            target / 100,
        )
    )
    tampil(
        Markup(
            '<p class="t-12 redup">Garis tegak = target {}%. Tanda {} hijau = diproyeksikan '
            "tercapai.</p>"
        ).format(target, tanda(True))
    )


def _ketercapaian(baris: CapaianUnit) -> Markup:
    return Markup('<span class="{}">{}</span>').format(
        "hijau" if baris.capaian.tercapai else "merah",
        format_persen(baris.capaian.ketercapaian, 1),
    )


def _kolom(judul_unit: str) -> list[Kolom]:
    return [
        Kolom(judul_unit, 328, lambda b: b.unit.nama),
        Kolom(
            "Dosen aktif 2025", 140, lambda b: format_angka(b.unit.dosen_aktif_2025), rata="kanan"
        ),
        Kolom(
            "Nilai 2025",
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
