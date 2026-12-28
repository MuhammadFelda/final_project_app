"""Grafik batang bertumpuk publikasi per tahun menurut jenis."""

from collections.abc import Sequence

from final_project_app.domain.luaran import PublikasiTahunan
from final_project_app.grafik.dasar import buat_figur, garis_bantu, tampilkan, tulis
from final_project_app.warna import ABU, AMBER, BIRU, PUTIH, TEKS

SUMBU_Y = (0, 200, 400, 600, 800)
LEBAR_BATANG = 88 / 150


def grafik_publikasi(per_tahun: Sequence[PublikasiTahunan]) -> None:
    tahun = [data.tahun for data in per_tahun]
    figur = buat_figur(
        tinggi=260,
        margin={"l": 51, "r": 14, "t": 24, "b": 28},
        rentang_x=(tahun[0] - 71 / 150, tahun[-1] + 136 / 150),
        rentang_y=(0, 800),
    )
    garis_bantu(figur, SUMBU_Y)
    for nilai in SUMBU_Y:
        tulis(figur, str(nilai), 0, nilai, 13, xref="paper", xanchor="right", xshift=-5)

    seri = (
        ("Jurnal Q1–Q4", "jurnal", BIRU),
        ("Seminar/prosiding", "seminar", AMBER),
        ("Lainnya", "lainnya", ABU),
    )
    for nama, kolom, warna in seri:
        figur.add_bar(
            name=nama,
            x=tahun,
            y=[getattr(data, kolom) for data in per_tahun],
            width=LEBAR_BATANG,
            marker={"color": warna, "line": {"color": PUTIH, "width": 2}},
            hovertemplate="%{y}",
        )
    for data in per_tahun:
        total = data.jurnal + data.seminar + data.lainnya
        tulis(figur, str(total), data.tahun, total, 15, warna=TEKS, tebal=600, yshift=8)
        tulis(figur, str(data.tahun), data.tahun, 0, 13, yshift=-15)
    figur.update_layout(barmode="stack", hovermode="x unified", barcornerradius=4)
    tampilkan(figur, "publikasi")
