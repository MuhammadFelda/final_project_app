"""Grafik bar mendatar: proyeksi 2029 tiap departemen dengan garis target."""

from collections.abc import Sequence

from final_project_app.domain.capaian import CapaianUnit
from final_project_app.grafik.dasar import buat_figur, garis_bantu, tampilkan, tulis
from final_project_app.komponen.ikon import alamat_data
from final_project_app.komponen.umum import gambar_tanda
from final_project_app.util.format import format_persen
from final_project_app.warna import BIRU, SUKSES_700, TEKS, TEKS_SEKUNDER

TINGGI_BAR = 28
JARAK_BARIS = 56
RUANG_ATAS = 12
LEBAR_PLOT = 708
"""Lebar bidang grafik di Figma, untuk mengubah jarak piksel menjadi persen."""


def grafik_departemen(perbandingan: Sequence[CapaianUnit], target: float) -> None:
    # Sumbu y memakai piksel dari atas, supaya tinggi dan jarak bar sama dengan Figma.
    tinggi_plot = len(perbandingan) * JARAK_BARIS + RUANG_ATAS
    figur = buat_figur(
        tinggi=tinggi_plot + 52,
        margin={"l": 240, "r": 74, "t": 24, "b": 28},
        rentang_x=(0, 100),
        rentang_y=(tinggi_plot, 0),
    )
    sumbu = range(0, 101, 25)
    garis_bantu(figur, sumbu, "x")
    for persen in sumbu:
        tulis(figur, f"{persen}%", persen, 0, 13, yref="paper", yshift=-16)

    posisi = [
        RUANG_ATAS + TINGGI_BAR / 2 + nomor * JARAK_BARIS for nomor in range(len(perbandingan))
    ]
    figur.add_bar(
        orientation="h",
        x=[baris.capaian.proyeksi for baris in perbandingan],
        y=posisi,
        width=TINGGI_BAR,
        marker={"color": BIRU},
        customdata=[baris.unit.nama for baris in perbandingan],
        hovertemplate="%{customdata}<extra></extra>",
    )
    for y, baris in zip(posisi, perbandingan, strict=True):
        tulis(figur, baris.unit.nama, 0, y, 15, warna=TEKS, xanchor="right", xshift=-12)
        _tulis_nilai(figur, baris, y)

    figur.add_vline(target, line_color=TEKS_SEKUNDER, line_width=2, line_dash="6px,4px")
    tulis(figur, f"Target {target}%", target, 1, 12, tebal=600, yref="paper", yshift=14)
    tampilkan(figur, "departemen")


def _tulis_nilai(figur, baris: CapaianUnit, y: float) -> None:
    capaian = baris.capaian
    geser = 7
    if capaian.tercapai:
        figur.add_layout_image(
            source=alamat_data(gambar_tanda(tercapai=True)),
            xref="x",
            yref="y",
            x=capaian.proyeksi + geser / LEBAR_PLOT * 100,
            y=y,
            sizex=14 / LEBAR_PLOT * 100,
            sizey=14,
            xanchor="left",
            yanchor="middle",
        )
        geser += 15
    tulis(
        figur,
        format_persen(capaian.proyeksi),
        capaian.proyeksi,
        y,
        15,
        warna=SUKSES_700 if capaian.tercapai else TEKS,
        tebal=600,
        xanchor="left",
        xshift=geser,
    )
