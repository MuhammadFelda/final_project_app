"""Grafik garis kegiatan dan luaran per tahun di Beranda."""

from final_project_app.domain.beranda import TrenTahunan
from final_project_app.grafik.dasar import (
    buat_figur,
    garis_bantu,
    garis_halus,
    tampilkan,
    tulis,
)
from final_project_app.warna import ABU, AMBER, BIRU, PUTIH

SUMBU_Y = (0, 200, 400, 600, 800)
TAHUN = range(2020, 2027)


def grafik_tahunan(tren: TrenTahunan) -> None:
    figur = buat_figur(
        tinggi=230,
        margin={"l": 40, "r": 16, "t": 10, "b": 26},
        rentang_x=(2020 - 12 / 157, 2026 + 12 / 157),
        rentang_y=(0, 800),
    )
    garis_bantu(figur, SUMBU_Y)
    for nilai in SUMBU_Y:
        tulis(figur, str(nilai), 0, nilai, 11, xref="paper", xanchor="left", xshift=-40, yshift=1)
    for tahun in TAHUN:
        tulis(figur, str(tahun), tahun, 0, 11, yshift=-14)

    seri = (
        ("Kegiatan", tren.kegiatan, BIRU, "solid", 0.25),
        ("Publikasi", tren.publikasi, AMBER, "2px,5px", None),
        ("HKI", tren.hki, ABU, "7px,5px", None),
    )
    for nama, data, warna, pola, arsir in seri:
        garis_halus(figur, list(data.items()), warna, pola=pola, arsir=arsir)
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
    tampilkan(figur, "tahunan")
