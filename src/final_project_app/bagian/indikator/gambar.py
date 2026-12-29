"""Grafik kecil di dalam kartu, dibuat sebagai gambar SVG."""

import math
from collections.abc import Sequence

from markupsafe import Markup

from final_project_app import warna as w
from final_project_app.domain.capaian import Deret
from final_project_app.domain.indikator import TAHUN_TARGET
from final_project_app.komponen.ikon import alamat_data
from final_project_app.util.kurva import path_area, path_kurva


def _gambar(isi: str, lebar: int, tinggi: int, kelas: str) -> Markup:
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {lebar} {tinggi}" fill="none">'
        f"{isi}</svg>"
    )
    return Markup('<img class="{}" alt="" src="{}">').format(kelas, alamat_data(svg))


def _garis_berarsir(titik: Sequence[tuple[float, float]], y_dasar: float, kepekatan: float) -> str:
    """Garis biru dengan arsiran yang memudar ke bawah."""
    return (
        '<linearGradient id="arsir" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{w.BIRU}" stop-opacity="{kepekatan}"/>'
        f'<stop offset="1" stop-color="{w.BIRU}" stop-opacity="0"/></linearGradient>'
        f'<path d="{path_area(titik, y_dasar)}" fill="url(#arsir)"/>'
        f'<path d="{path_kurva(titik)}" stroke="{w.BIRU}" stroke-width="2"/>'
    )


TAHUN_AWAL = 2020
"""Semua kartu mulai dari tahun yang sama supaya bisa dibandingkan."""


def cincin_capaian(tercapai: int, total: int) -> Markup:
    ukuran, tebal = 180, 13
    radius = (ukuran - tebal) / 2
    keliling = 2 * math.pi * radius
    lingkaran = f'cx="{ukuran / 2}" cy="{ukuran / 2}" r="{radius}" stroke-width="{tebal}"'
    gambar = _gambar(
        f'<circle {lingkaran} stroke="{w.PRIMER_50}"/>'
        f'<circle {lingkaran} stroke="{w.SUKSES}" transform="rotate(-90 90 90)" '
        f'stroke-dasharray="{tercapai / total * keliling:.2f} {keliling:.2f}"/>',
        ukuran,
        ukuran,
        "cincin-gambar",
    )
    return Markup(
        '<div class="cincin">{}<p><span class="cincin-angka">{}/{}</span>'
        '<span class="t-kecil redup">tercapai</span></p></div>'
    ).format(gambar, tercapai, total)


def mini_tren(deret: Deret, target: float) -> Markup:
    """Riwayat (biru), proyeksi (emas), dan target (titik-titik) di kartu indikator."""
    lebar, tinggi, tepi = 288, 56, 4.3
    awal = min(TAHUN_AWAL, deret.historis[0].tahun)

    def posisi(tahun: int, nilai: float) -> tuple[float, float]:
        bagian = (tahun - awal) / (TAHUN_TARGET - awal)
        return tepi + bagian * (lebar - 2 * tepi), _tinggi(nilai)

    def _tinggi(nilai: float) -> float:
        return tinggi - 4 - nilai * 0.48

    riwayat = [posisi(titik.tahun, titik.nilai) for titik in deret.historis]
    proyeksi = [riwayat[-1], *(posisi(titik.tahun, titik.nilai) for titik in deret.proyeksi)]
    x_akhir, y_akhir = proyeksi[-1]
    y_target = _tinggi(target)
    return _gambar(
        f'<path d="M{tepi},{y_target}H{lebar - tepi}" stroke="{w.ABU}" stroke-dasharray="2 3"/>'
        + _garis_berarsir(riwayat, _tinggi(0), 0.25)
        + f'<path d="{path_kurva(proyeksi)}" stroke="{w.AMBER}" stroke-width="2" '
        'stroke-dasharray="5 4"/>'
        f'<circle cx="{x_akhir}" cy="{y_akhir}" r="3.5" fill="{w.AMBER}" stroke="{w.PUTIH}" '
        'stroke-width="1.5"/>',
        lebar,
        tinggi,
        "mini-tren",
    )


def grafik_riwayat(deret: Deret) -> Markup:
    lebar, tinggi = 210, 40
    nilai = [titik.nilai for titik in deret.historis]
    terendah = min(nilai)
    rentang = max(nilai) - terendah or 1
    titik = [
        (i / (len(nilai) - 1) * lebar, 36 - (n - terendah) / rentang * 32)
        for i, n in enumerate(nilai)
    ]
    return _gambar(_garis_berarsir(titik, tinggi, 0.3), lebar, tinggi, "grafik-riwayat")
