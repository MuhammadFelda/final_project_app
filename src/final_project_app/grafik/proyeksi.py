"""Grafik tren satu indikator: nilai nyata, proyeksi, rentang keyakinan, dan garis target."""

import math

import plotly.graph_objects as go
import streamlit as st
from markupsafe import Markup

from final_project_app.domain.capaian import Deret, TitikProyeksi
from final_project_app.grafik.dasar import (
    buat_figur,
    garis_bantu,
    garis_halus,
    simpan_figur,
    tampilkan,
    transparan,
    tulis,
)
from final_project_app.komponen.html import gabung, tampil
from final_project_app.util.format import format_desimal, format_persen
from final_project_app.warna import AMBER, BIRU, GARIS, PUTIH, SUKSES_50, SUKSES_700, TEKS_SEKUNDER

TINGGI = 330
MARGIN = {"l": 40, "r": 108, "t": 12, "b": 28}
TINGGI_PLOT = TINGGI - MARGIN["t"] - MARGIN["b"]
TINGGI_TOOLTIP = 96


def grafik_proyeksi(deret: Deret, target: float) -> None:
    maks, _ = _sumbu_y(deret, target)
    with st.container(key="kotak-grafik-proyeksi"):
        tampilkan(_susun_figur(deret, target), "proyeksi")
        # Seperti di Figma, keterangan tahun terakhir terlihat sejak awal.
        tampil(_tooltip_tetap(deret.proyeksi[-1], target, maks))


@simpan_figur
def _susun_figur(deret: Deret, target: float) -> go.Figure:
    aktual = [(titik.tahun, titik.nilai) for titik in deret.historis]
    proyeksi = [(titik.tahun, titik.nilai) for titik in deret.proyeksi]
    maks, langkah = _sumbu_y(deret, target)
    figur = buat_figur(TINGGI, MARGIN, (aktual[0][0], proyeksi[-1][0]), (0, maks))

    _gambar_sumbu(figur, [tahun for tahun, _ in aktual + proyeksi], maks, langkah)
    _gambar_batas_proyeksi(figur, aktual[-1][0], maks)
    _gambar_pita(figur, deret)
    _gambar_target(figur, target)
    garis_halus(figur, aktual, BIRU, arsir=0.3)
    garis_halus(figur, [aktual[-1], *proyeksi], AMBER, pola="6px,4px")
    _gambar_titik(figur, aktual, BIRU)
    _gambar_titik(figur, proyeksi, AMBER)
    _gambar_titik_akhir(figur, proyeksi[-1])
    tulis(
        figur,
        format_persen(aktual[-1][1], 1),
        *aktual[-1],
        12,
        warna=BIRU,
        tebal=600,
        yshift=14,
    )
    _pasang_tooltip(figur, deret, target)
    return figur


def _sumbu_y(deret: Deret, target: float) -> tuple[int, int]:
    """Batas atas dan jarak garis bantu, supaya garis target selalu terlihat."""
    tertinggi = max(
        target,
        *(titik.nilai for titik in deret.historis),
        *(titik.ci[1] for titik in deret.proyeksi),
    )
    maks = (math.floor(tertinggi / 10) + 1) * 10
    return (100, 25) if maks > 80 else (maks, 10)


def _gambar_sumbu(figur: go.Figure, tahun: list[int], maks: int, langkah: int) -> None:
    nilai_bantu = range(0, maks + 1, langkah)
    garis_bantu(figur, nilai_bantu)
    for nilai in nilai_bantu:
        tulis(figur, f"{nilai}%", 0, nilai, 12, xref="paper", xanchor="right", xshift=-10)
    for nilai in tahun:
        tulis(figur, str(nilai), nilai, 0, 12, yshift=-18)


def _gambar_batas_proyeksi(figur: go.Figure, tahun: int, maks: int) -> None:
    garis_bantu(figur, [tahun], "x", line_color=GARIS, line_dash="3px,3px")
    tulis(figur, "Proyeksi →", tahun, maks, 11, tebal=500, xanchor="left", xshift=5, yshift=-9)


def _gambar_pita(figur: go.Figure, deret: Deret) -> None:
    terakhir = deret.historis[-1]
    atas = [(terakhir.tahun, terakhir.nilai), *((t.tahun, t.ci[1]) for t in deret.proyeksi)]
    bawah = [(t.tahun, t.ci[0]) for t in reversed(deret.proyeksi)]
    x, y = zip(*atas, *bawah, strict=True)
    figur.add_scatter(
        x=x,
        y=y,
        mode="lines",
        line={"width": 0},
        fill="toself",
        fillcolor=transparan(AMBER, 0.15),
        hoverinfo="skip",
    )


def _gambar_target(figur: go.Figure, target: float) -> None:
    figur.add_hline(target, line_color=SUKSES_700, line_width=1.5, line_dash="4px,4px")
    figur.add_shape(
        type="path",
        path="M14,10H76Q82,10 82,4V-2Q82,-8 76,-8H14Q8,-8 8,-2V4Q8,10 14,10Z",
        xref="paper",
        xsizemode="pixel",
        xanchor=1,
        ysizemode="pixel",
        yanchor=target,
        fillcolor=SUKSES_50,
        line_width=0,
    )
    tulis(
        figur,
        f"Target {target}%",
        1,
        target,
        11,
        warna=SUKSES_700,
        tebal=600,
        xref="paper",
        xanchor="left",
        xshift=14,
        yshift=1,
    )


def _gambar_titik(figur: go.Figure, titik: list[tuple[int, float]], warna: str) -> None:
    x, y = zip(*titik, strict=True)
    figur.add_scatter(
        x=x,
        y=y,
        mode="markers",
        marker={"size": 6, "color": PUTIH, "line": {"color": warna, "width": 2}},
        cliponaxis=False,
        hoverinfo="skip",
    )


def _gambar_titik_akhir(figur: go.Figure, titik: tuple[int, float]) -> None:
    """Penanda tahun terakhir: garis tegak dan titik dengan lingkaran pudar."""
    figur.add_vline(1, xref="paper", line_color=GARIS, line_width=1, layer="between")
    for ukuran, warna, tepi in ((16, transparan(AMBER, 0.25), 0), (8, AMBER, 2.5)):
        figur.add_scatter(
            x=[titik[0]],
            y=[titik[1]],
            mode="markers",
            marker={"size": ukuran, "color": warna, "line": {"color": PUTIH, "width": tepi}},
            cliponaxis=False,
            hoverinfo="skip",
        )


def _isi_tooltip(titik, target: float) -> list[tuple[str, str, str]]:
    """Baris keterangan: label, nilai, dan warna kotaknya."""
    baris = [("Target RIPI", f"{target}%", SUKSES_700)]
    if isinstance(titik, TitikProyeksi):
        rentang = f"{format_desimal(titik.ci[0], 1)}–{format_persen(titik.ci[1], 1)}"
        baris.insert(0, ("Rentang 95%", rentang, transparan(AMBER, 0.3)))
        return [("Proyeksi", format_persen(titik.nilai, 1), AMBER), *baris]
    return [("Aktual", format_persen(titik.nilai, 1), BIRU), *baris]


def _pasang_tooltip(figur: go.Figure, deret: Deret, target: float) -> None:
    semua = [*deret.historis, *deret.proyeksi]
    isi = [
        f"<b>{titik.tahun}</b>"
        + "".join(
            f'<br><span style="color:{warna}">■</span> '
            f'<span style="color:{TEKS_SEKUNDER}">{label}</span>  <b>{nilai}</b>&nbsp;'
            for label, nilai, warna in _isi_tooltip(titik, target)
        )
        for titik in semua
    ]
    figur.add_scatter(
        x=[titik.tahun for titik in semua],
        y=[titik.nilai for titik in semua],
        mode="markers",
        marker={"size": 12, "opacity": 0},
        text=isi,
        hovertemplate="%{text}<extra></extra>",
    )
    figur.update_layout(hovermode="closest", hoverdistance=-1)


def _tooltip_tetap(titik: TitikProyeksi, target: float, maks: int) -> Markup:
    y_titik = MARGIN["t"] + (1 - titik.nilai / maks) * TINGGI_PLOT
    atas = min(max(y_titik + 15.5, 32), TINGGI - MARGIN["b"] - TINGGI_TOOLTIP)
    baris = gabung(
        Markup('<p><i style="background:{}"></i><span class="redup">{}</span><b>{}</b></p>').format(
            warna, label, nilai
        )
        for label, nilai, warna in _isi_tooltip(titik, target)
    )
    return Markup('<div class="tooltip-grafik" style="top:{:.1f}px"><b>{}</b>{}</div>').format(
        atas, titik.tahun, baris
    )
