"""Dasar semua grafik Plotly: ukuran, warna, sumbu, dan tooltip sesuai Figma."""

from collections.abc import Iterable, Sequence
from itertools import count

import plotly.graph_objects as go
import streamlit as st

from final_project_app.util.kurva import Titik, titik_kurva
from final_project_app.warna import GARIS, GARIS_LEMBUT, PUTIH, TEKS, TEKS_SEKUNDER

FONT = "Plus Jakarta Sans, sans-serif"
JUMLAH_LANGKAH = 4
"""Banyaknya jarak antara garis bantu mendatar."""


def transparan(warna: str, kepekatan: float) -> str:
    """Kode warna heksadesimal menjadi rgba."""
    merah, hijau, biru = (int(warna[i : i + 2], 16) for i in (1, 3, 5))
    return f"rgba({merah},{hijau},{biru},{kepekatan})"


def buat_figur(
    tinggi: int,
    margin: dict[str, int],
    rentang_x: Sequence[float],
    rentang_y: Sequence[float],
) -> go.Figure:
    """Kanvas kosong. `margin` berisi kiri (l), kanan (r), atas (t), dan bawah (b) dalam piksel."""
    sumbu = {
        "fixedrange": True,
        "showgrid": False,
        "zeroline": False,
        "showticklabels": False,
        "showspikes": False,
    }
    figur = go.Figure()
    figur.update_layout(
        height=tinggi,
        margin={**margin, "pad": 0, "autoexpand": False},
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"family": FONT, "color": TEKS_SEKUNDER},
        showlegend=False,
        xaxis={**sumbu, "range": list(rentang_x)},
        yaxis={**sumbu, "range": list(rentang_y)},
        hoverlabel={
            "bgcolor": PUTIH,
            "bordercolor": GARIS,
            "font": {"family": FONT, "size": 12, "color": TEKS},
        },
    )
    return figur


def garis_bantu(figur: go.Figure, posisi: Iterable[float], arah: str = "y", **pilihan) -> None:
    """Garis tipis di belakang data, mendatar (`arah="y"`) atau tegak (`arah="x"`)."""
    tambah = figur.add_hline if arah == "y" else figur.add_vline
    gaya = {"line_color": GARIS_LEMBUT, "line_width": 1, "layer": "below", **pilihan}
    for nilai in posisi:
        tambah(nilai, **gaya)


def tulis(figur: go.Figure, teks: str, x: float, y: float, ukuran: int, **pilihan) -> None:
    """Teks pada posisi data. Geser dengan `xshift` dan `yshift` dalam piksel."""
    warna = pilihan.pop("warna", TEKS_SEKUNDER)
    tebal = pilihan.pop("tebal", 400)
    pilihan = {"xanchor": "center", "yanchor": "middle"} | pilihan
    figur.add_annotation(
        text=teks,
        x=x,
        y=y,
        showarrow=False,
        borderpad=0,
        font={"size": ukuran, "color": warna, "weight": tebal},
        **pilihan,
    )


def garis_halus(
    figur: go.Figure,
    titik: Sequence[Titik],
    warna: str,
    *,
    pola: str = "solid",
    arsir: float | None = None,
) -> None:
    """Garis melengkung. `arsir` memberi warna yang memudar dari garis sampai nilai nol."""
    x, y = zip(*titik_kurva(titik), strict=True)
    if arsir is not None:
        figur.add_scatter(
            x=x,
            y=y,
            mode="lines",
            line={"width": 0},
            fill="tozeroy",
            fillgradient={
                "type": "vertical",
                "start": 0,
                "stop": max(y),
                "colorscale": [[0, transparan(warna, 0)], [1, transparan(warna, arsir)]],
            },
            hoverinfo="skip",
        )
    figur.add_scatter(
        x=x,
        y=y,
        mode="lines",
        line={"color": warna, "width": 2.5, "dash": pola, "simplify": False},
        hoverinfo="skip",
    )


simpan_figur = st.cache_resource(show_spinner=False, max_entries=200)
"""Penyimpan figur. Menyusun figur Plotly lambat, padahal hasilnya sama untuk data yang sama."""


def titik_sumbu(tertinggi: float) -> range:
    """Letak garis bantu mendatar dari nol sampai sedikit di atas nilai tertinggi."""
    langkah = next(
        dasar * 10**pangkat
        for pangkat in count()
        for dasar in (5, 10, 20, 25)
        if dasar * 10**pangkat * JUMLAH_LANGKAH >= tertinggi
    )
    return range(0, langkah * JUMLAH_LANGKAH + 1, langkah)


def tampilkan(figur: go.Figure, nama: str) -> None:
    st.plotly_chart(
        figur,
        key=f"grafik-{nama}",
        theme=None,
        config={"displayModeBar": False, "scrollZoom": False},
    )
