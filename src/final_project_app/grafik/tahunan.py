"""Grafik garis kegiatan dan luaran per tahun di Beranda."""

import plotly.graph_objects as go

from final_project_app.domain.beranda import TrenTahunan
from final_project_app.grafik.dasar import (
    buat_figur,
    garis_bantu,
    garis_halus,
    simpan_figur,
    tampilkan,
    titik_sumbu,
    tulis,
)
from final_project_app.warna import AMBER, BIRU, BIRU_MUDA, COKELAT, PUTIH


def grafik_tahunan(tren: TrenTahunan) -> None:
    tampilkan(_susun_figur(tren), "tahunan")


@simpan_figur
def _susun_figur(tren: TrenTahunan) -> go.Figure:
    semua = (tren.penelitian, tren.pengabdian, tren.publikasi, tren.hki)
    ada = [data for data in semua if data]
    tahun_awal, tahun_akhir = min(map(min, ada)), max(map(max, ada))
    sumbu_y = titik_sumbu(max(max(data.values()) for data in ada))
    figur = buat_figur(
        tinggi=230,
        margin={"l": 40, "r": 16, "t": 10, "b": 26},
        rentang_x=(tahun_awal - 12 / 157, tahun_akhir + 12 / 157),
        rentang_y=(0, sumbu_y[-1]),
    )
    garis_bantu(figur, sumbu_y)
    for nilai in sumbu_y:
        tulis(figur, str(nilai), 0, nilai, 11, xref="paper", xanchor="left", xshift=-40, yshift=1)
    for tahun in range(tahun_awal, tahun_akhir + 1):
        tulis(figur, str(tahun), tahun, 0, 11, yshift=-14)

    # Kegiatan memakai garis penuh bernuansa biru, luaran garis putus-putus bernuansa cokelat.
    seri = (
        ("Penelitian", tren.penelitian, BIRU, "solid"),
        ("Pengabdian", tren.pengabdian, BIRU_MUDA, "solid"),
        ("Publikasi", tren.publikasi, AMBER, "2px,5px"),
        ("HKI", tren.hki, COKELAT, "7px,5px"),
    )
    for nama, data, warna, pola in seri:
        if not data:
            continue
        garis_halus(figur, list(data.items()), warna, pola=pola)
        figur.add_scatter(
            name=nama,
            x=list(data),
            y=list(data.values()),
            mode="markers",
            marker={"size": 9, "color": warna, "line": {"color": PUTIH, "width": 2}},
            cliponaxis=False,
            hovertemplate="%{y}",
        )
    figur.update_layout(hovermode="x unified")
    return figur
