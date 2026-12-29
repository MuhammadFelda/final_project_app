"""Grafik proyeksi beberapa indikator sekaligus di Beranda."""

from collections import defaultdict
from collections.abc import Sequence

import plotly.graph_objects as go

from final_project_app.domain.capaian import Capaian
from final_project_app.grafik.dasar import (
    buat_figur,
    garis_bantu,
    garis_halus,
    simpan_figur,
    tampilkan,
    transparan,
    tulis,
)
from final_project_app.util.format import format_persen
from final_project_app.warna import (
    AMBER,
    BIRU,
    BIRU_MUDA,
    COKELAT,
    GARIS,
    MERAH_MUDA,
    PUTIH,
    SUKSES_700,
    TEKS,
    UNGU,
)

WARNA_GARIS = (BIRU, AMBER, UNGU, COKELAT, BIRU_MUDA, MERAH_MUDA)
"""Dipakai berurutan, satu warna untuk satu indikator."""
KEPEKATAN_REDUP = 0.2
"""Untuk garis lain saat satu indikator disorot."""
RUANG_TARGET = 1.7
"""Ruang kosong di kiri tahun pertama, dalam tahun, untuk tulisan target."""
JARAK_KURSOR = 28
"""Dalam piksel. Lebih dari ini, angka tahun sebelahnya bisa ikut tampil."""
JARAK_LABEL = 6
"""Jarak terdekat dua label di ujung garis, dalam persen."""


def grafik_proyeksi_gabungan(daftar: Sequence[Capaian], disorot: str | None) -> None:
    """`disorot` berisi kode indikator yang ditonjolkan beserta rentang keyakinannya."""
    tampilkan(_susun_figur(tuple(daftar), disorot), "proyeksi-gabungan")


@simpan_figur
def _susun_figur(daftar: tuple[Capaian, ...], disorot: str | None) -> go.Figure:
    tersedia = [
        (capaian, warna)
        for capaian, warna in zip(daftar, WARNA_GARIS, strict=False)
        if capaian.tersedia
    ]
    tahun_awal = min(c.deret.historis[0].tahun for c, _ in tersedia)
    tahun_nyata = max(c.deret.historis[-1].tahun for c, _ in tersedia)
    tahun_akhir = max(c.deret.proyeksi[-1].tahun for c, _ in tersedia)
    figur = buat_figur(
        tinggi=350,
        margin={"l": 40, "r": 104, "t": 10, "b": 26},
        rentang_x=(tahun_awal - RUANG_TARGET, tahun_akhir + 0.08),
        rentang_y=(-2, 108),
    )
    _gambar_sumbu(figur, range(tahun_awal, tahun_akhir + 1), tahun_nyata)
    _gambar_target(figur, [c for c, _ in tersedia if disorot in (None, c.indikator.kode)])
    for capaian, warna in tersedia:
        if capaian.indikator.kode == disorot:
            _gambar_pita(figur, capaian, warna)
    for capaian, warna in tersedia:
        redup = disorot not in (None, capaian.indikator.kode)
        _gambar_garis(figur, capaian, transparan(warna, KEPEKATAN_REDUP) if redup else warna)
    _tulis_ujung_garis(figur, tersedia, disorot)
    figur.update_layout(hovermode="x unified", hoverdistance=JARAK_KURSOR)
    return figur


def _gambar_sumbu(figur: go.Figure, semua_tahun: range, tahun_nyata: int) -> None:
    garis_bantu(figur, range(0, 101, 25))
    for nilai in range(0, 101, 25):
        tulis(figur, f"{nilai}%", 0, nilai, 11, xref="paper", xanchor="left", xshift=-40)
    for tahun in semua_tahun:
        tulis(figur, str(tahun), tahun, 0, 11, yshift=-18)
    garis_bantu(figur, [tahun_nyata], "x", line_color=GARIS, line_dash="3px,3px")
    for teks, sisi, geser in (("Data nyata", "right", -8), ("Proyeksi", "left", 8)):
        tulis(figur, teks, tahun_nyata, 107, 11, tebal=600, xanchor=sisi, xshift=geser)


def _gambar_target(figur: go.Figure, daftar: Sequence[Capaian]) -> None:
    """Satu garis untuk setiap target. Target yang paling banyak dipakai tidak menyebut kodenya."""
    per_target = defaultdict(list)
    for capaian in daftar:
        per_target[capaian.indikator.target].append(capaian.indikator.kode)
    terbanyak = max(per_target, key=lambda target: len(per_target[target]))
    for target, kode in per_target.items():
        figur.add_hline(
            target, line_color=SUKSES_700, line_width=1.5, line_dash="4px,4px", layer="below"
        )
        umum = target == terbanyak and len(daftar) > 1
        tulis(
            figur,
            f"Target {target}%" if umum else f"Target {target}% · {', '.join(kode)}",
            0,
            target,
            11,
            warna=SUKSES_700,
            tebal=600,
            xref="paper",
            xanchor="left",
            xshift=4,
            yshift=9,
        )


def _gambar_pita(figur: go.Figure, capaian: Capaian, warna: str) -> None:
    terakhir, proyeksi = capaian.deret.historis[-1], capaian.deret.proyeksi
    tahun = [titik.tahun for titik in proyeksi]
    figur.add_scatter(
        x=[terakhir.tahun, *tahun, *reversed(tahun)],
        y=[
            terakhir.nilai,
            *(titik.ci[1] for titik in proyeksi),
            *(titik.ci[0] for titik in reversed(proyeksi)),
        ],
        mode="lines",
        line={"width": 0},
        fill="toself",
        fillcolor=transparan(warna, 0.14),
        hoverinfo="skip",
    )


def _gambar_garis(figur: go.Figure, capaian: Capaian, warna: str) -> None:
    """Data nyata melengkung. Proyeksi garis lurus antartitik karena modelnya linear."""
    historis = [(titik.tahun, titik.nilai) for titik in capaian.deret.historis]
    proyeksi = [(titik.tahun, titik.nilai) for titik in capaian.deret.proyeksi]
    garis_halus(figur, historis, warna)
    x, y = zip(historis[-1], *proyeksi, strict=True)
    figur.add_scatter(
        x=x,
        y=y,
        mode="lines",
        line={"color": warna, "width": 2.5, "dash": "6px,5px"},
        hoverinfo="skip",
    )
    x, y = zip(*historis, *proyeksi, strict=True)
    isi = [warna] * len(historis) + [PUTIH] * len(proyeksi)
    tepi = [PUTIH] * len(historis) + [warna] * len(proyeksi)
    figur.add_scatter(
        name=capaian.indikator.kode,
        x=x,
        y=y,
        mode="markers",
        marker={"size": 8, "color": isi, "line": {"color": tepi, "width": 2}},
        cliponaxis=False,
        text=[format_persen(nilai, 1) for nilai in y],
        hovertemplate="%{text}",
    )


def _tulis_ujung_garis(
    figur: go.Figure, tersedia: Sequence[tuple[Capaian, str]], disorot: str | None
) -> None:
    """Kode dan proyeksi di kanan setiap garis. Label yang berdekatan digeser ke bawah."""
    batas = float("inf")
    for capaian, warna in sorted(tersedia, key=lambda isi: isi[0].proyeksi, reverse=True):
        batas = min(capaian.proyeksi, batas - JARAK_LABEL)
        kode = capaian.indikator.kode
        redup = disorot not in (None, kode)
        tulis(
            figur,
            f'<span style="color:{warna}">●</span> {kode} '
            f"<b>{format_persen(capaian.proyeksi, 1)}</b>",
            1,
            batas,
            11,
            warna=TEKS,
            xref="paper",
            xanchor="left",
            xshift=8,
            opacity=0.35 if redup else 1,
        )
