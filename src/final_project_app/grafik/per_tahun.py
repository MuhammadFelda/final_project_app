"""Grafik batang bertumpuk per tahun."""

from collections.abc import Sequence
from dataclasses import dataclass

import plotly.graph_objects as go

from final_project_app.grafik.dasar import (
    buat_figur,
    garis_bantu,
    simpan_figur,
    tampilkan,
    titik_sumbu,
    tulis,
)
from final_project_app.util.format import format_angka, format_persen
from final_project_app.warna import PUTIH, TEKS

LEBAR_BATANG = 0.5
"""Bagian dari jarak antartahun."""


@dataclass(frozen=True)
class Seri:
    """Satu warna di grafik."""

    nama: str
    warna: str
    nilai: dict[int, float]
    """Nilai setiap tahun."""


def grafik_per_tahun(nama: str, seri: Sequence[Seri], *, persen: bool = False) -> None:
    if not seri or not any(s.nilai for s in seri):
        return
    tampilkan(_susun_figur(seri, persen), nama)


@simpan_figur
def _susun_figur(seri: Sequence[Seri], persen: bool) -> go.Figure:
    total = {tahun: sum(s.nilai[tahun] for s in seri) for tahun in seri[0].nilai}
    sumbu_y = range(0, 101, 25) if persen else titik_sumbu(max(total.values()))
    figur = buat_figur(
        tinggi=260,
        margin={"l": 48, "r": 4, "t": 24, "b": 28},
        rentang_x=(min(total) - 0.5, max(total) + 0.5),
        rentang_y=(0, sumbu_y[-1]),
    )
    garis_bantu(figur, sumbu_y)
    for nilai in sumbu_y:
        label = f"{nilai}%" if persen else format_angka(nilai)
        tulis(figur, label, 0, nilai, 12, xref="paper", xanchor="right", xshift=-10)

    for s in seri:
        figur.add_bar(
            name=s.nama,
            x=list(s.nilai),
            y=list(s.nilai.values()),
            width=LEBAR_BATANG,
            marker={"color": s.warna, "line": {"color": PUTIH, "width": 2}},
            text=[format_persen(n) if persen else format_angka(n) for n in s.nilai.values()],
            textposition="none",
            hovertemplate="%{text}",
        )
    for tahun, jumlah in total.items():
        label = format_persen(jumlah, 1) if persen else format_angka(jumlah)
        tulis(figur, label, tahun, jumlah, 14, warna=TEKS, tebal=600, yshift=11)
        tulis(figur, str(tahun), tahun, 0, 12, yshift=-15)
    figur.update_layout(barmode="stack", hovermode="x unified", barcornerradius=4)
    return figur
