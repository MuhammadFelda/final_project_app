"""Grafik pada skala 0–100% yang dibuat dari HTML, jadi ringan dan sejajar dengan teksnya."""

from collections.abc import Sequence

from markupsafe import Markup

from final_project_app import warna as w
from final_project_app.domain.capaian import CapaianUnit
from final_project_app.komponen.html import gabung
from final_project_app.komponen.umum import legenda, tanda
from final_project_app.util.format import format_persen

WARNA_STATUS = {True: w.SUKSES, False: w.BAHAYA}
"""Warna batang untuk unit yang diproyeksikan tercapai dan tidak tercapai."""


def sumbu_persen() -> Markup:
    return Markup('<span class="sumbu-persen">{}</span>').format(
        gabung(Markup("<i>{}%</i>").format(persen) for persen in range(0, 101, 25))
    )


def legenda_status() -> Markup:
    return legenda(
        [
            (tanda(True) + "Tercapai", WARNA_STATUS[True]),
            (tanda(False) + "Tidak tercapai", WARNA_STATUS[False]),
        ]
    )


def batang_unit(perbandingan: Sequence[CapaianUnit], target: float) -> Markup:
    """Proyeksi 2029 tiap unit, dengan satu garis target untuk semua batang."""
    return Markup(
        '<div class="batang-unit" style="--target:{0}%">'
        '<p class="batang-target"><b>Target {0}%</b></p><ul>{1}</ul>{2}</div>'
    ).format(target, gabung(map(_batang, perbandingan)), sumbu_persen())


def _batang(baris: CapaianUnit) -> Markup:
    capaian = baris.capaian
    return Markup(
        '<li><p class="tumpuk j2"><b>{}</b><span class="t-12 redup">{} dosen aktif</span></p>'
        '<span class="skala"><i class="batang" style="width:{:.2f}%;background:{}"></i></span>'
        '<b class="batang-nilai">{}{}</b></li>'
    ).format(
        baris.unit.nama,
        baris.dosen_aktif,
        capaian.proyeksi,
        WARNA_STATUS[capaian.tercapai],
        tanda(capaian.tercapai),
        format_persen(capaian.proyeksi, 1),
    )
