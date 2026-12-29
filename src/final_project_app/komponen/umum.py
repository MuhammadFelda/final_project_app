"""Komponen tampilan kecil yang dipakai banyak halaman."""

from collections.abc import Iterable, Sequence

from markupsafe import Markup

from final_project_app import warna as w
from final_project_app.domain.capaian import Status
from final_project_app.domain.kpi import Kpi
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.ikon import alamat_data, ikon


def logo_pens() -> Markup:
    return Markup('<img class="logo-pens" alt="Logo PENS" src="app/static/gambar/logo-pens.png">')


def kepala_halaman(judul: str, keterangan: str) -> None:
    tampil(
        Markup(
            '<header class="tumpuk j4"><h1 class="t-h1">{}</h1>'
            '<p class="t-body redup">{}</p></header>'
        ).format(judul, keterangan)
    )


def callout(judul: str, isi: str, warna: str = "info") -> Markup:
    """Kotak catatan. `warna`: "info", "info-tegas" (Beranda), atau "peringatan"."""
    gambar = (
        ikon("peringatan", 24, w.PERINGATAN)
        if warna == "peringatan"
        else ikon("info", 24, w.PRIMER)
    )
    return Markup(
        '<div class="callout callout-{}">{}<div class="tumpuk j4">'
        '<p class="t-h3">{}</p><p class="t-body">{}</p></div></div>'
    ).format(warna, gambar, judul, isi)


def chip(isi: str, warna: str = "netral") -> Markup:
    """Label kecil berbentuk pil. Warna: primer, info, sukses, peringatan, bahaya, netral."""
    return Markup('<span class="chip chip-{} t-badge">{}</span>').format(warna, isi)


_LENCANA = {
    Status.TERCAPAI: ("sukses", ikon("centang", 14, w.SUKSES)),
    Status.TIDAK_TERCAPAI: ("bahaya", ikon("silang", 14, w.BAHAYA)),
    Status.MENUNGGU: ("peringatan", ""),
}


def lencana_status(status: Status) -> Markup:
    warna, gambar = _LENCANA[status]
    return Markup('<span class="lencana lencana-{} t-badge">{}{}</span>').format(
        warna, gambar, status
    )


def tanda(tercapai: bool) -> Markup:
    """Centang hijau atau silang merah di dalam teks. Ukurannya mengikuti ukuran teks."""
    if tercapai:
        garis, warna = "M2.2 8.6L4.6 12L11.6 2", w.SUKSES_700
    else:
        garis, warna = "M2 2L12 12M12 2L2 12", w.BAHAYA_700
    gambar = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 14 14" fill="none">'
        f'<path d="{garis}" stroke="{warna}" stroke-width="1.5"/></svg>'
    )
    return Markup('<img class="tanda" alt="" src="{}">').format(alamat_data(gambar))


def legenda(item: Iterable[tuple[str, str]], bentuk: str = "kotak") -> Markup:
    """Keterangan warna grafik. `item`: pasangan label dan warna dari warna.py.

    `bentuk`: "kotak" atau "garis".
    """
    return Markup('<ul class="legenda legenda-{}">{}</ul>').format(
        bentuk,
        gabung(
            Markup('<li><span style="background:{}"></span>{}</li>').format(warna, label)
            for label, warna in item
        ),
    )


def baris_kpi(daftar: Sequence[Kpi]) -> None:
    kartu = (
        Markup(
            '<div class="kpi"><span class="kpi-ikon">{}</span>'
            '<span class="t-kecil redup">{}</span><span class="t-kpi">{}</span>'
            '<span class="t-kecil redup">{}</span></div>'
        ).format(ikon(kpi.ikon, 22, w.PRIMER), kpi.label, kpi.nilai, kpi.catatan)
        for kpi in daftar
    )
    tampil(Markup('<div class="petak petak-4">{}</div>').format(gabung(kartu)))
