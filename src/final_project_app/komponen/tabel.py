"""Tabel dengan gaya Figma.

`tabel` menghasilkan HTML biasa. `tabel_interaktif` dipakai bila ada sel yang berisi widget
Streamlit, misalnya tombol atau kotak centang.
"""

from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
from typing import Any

import streamlit as st
from markupsafe import Markup

from final_project_app.komponen.html import gabung, tampil


@dataclass(frozen=True)
class Kolom:
    judul: str
    lebar: int
    """Lebar di Figma (px). Kolom melebar sebanding di layar yang lebih besar."""
    isi: Callable[[Any], Any]
    """Isi sel. Di `tabel_interaktif`, `None` berarti sel sudah diisi widget."""
    rata: str = "kiri"
    kelas: str = ""
    jarak_kiri: int = 0


@dataclass(frozen=True)
class _Gaya:
    tepi: int
    jarak: int


_GAYA = {
    "longgar": _Gaya(tepi=16, jarak=0),
    "bergaris": _Gaya(tepi=16, jarak=12),
    "padat": _Gaya(tepi=16, jarak=12),
    "ringan": _Gaya(tepi=12, jarak=12),
}


def teks_potong(isi: str, lengkap: str | None = None) -> Markup:
    """Teks yang dipotong setelah dua baris. Teks lengkapnya muncul saat disorot."""
    return Markup('<span class="potong" title="{}">{}</span>').format(lengkap or isi, isi)


def _bantalan(kolom: Sequence[Kolom], gaya: _Gaya) -> list[tuple[int, int]]:
    """Jarak kiri dan kanan tiap kolom."""
    akhir = len(kolom) - 1
    return [
        ((gaya.tepi if i == 0 else 0) + k.jarak_kiri, gaya.tepi if i == akhir else gaya.jarak)
        for i, k in enumerate(kolom)
    ]


def _lebar_kolom(kolom: Sequence[Kolom], bantalan: Sequence[tuple[int, int]]) -> list[int]:
    return [
        k.lebar + kiri + kanan - k.jarak_kiri
        for k, (kiri, kanan) in zip(kolom, bantalan, strict=True)
    ]


def _sel(tag: str, isi: Any, kolom: Kolom, bantalan: tuple[int, int], kelas: str = "") -> Markup:
    return Markup(
        '<{tag} class="rata-{rata} {kelas}" style="padding-left:{kiri}px;padding-right:{kanan}px">'
        "{isi}</{tag}>"
    ).format(tag=tag, rata=kolom.rata, kelas=kelas, kiri=bantalan[0], kanan=bantalan[1], isi=isi)


def tabel(
    kolom: Sequence[Kolom],
    data: Sequence[Any],
    kepadatan: str = "longgar",
    *,
    sudut: str = "semua",
    tinggi: int | None = None,
    pesan_kosong: str = "Tidak ada data yang cocok.",
) -> Markup:
    """Tabel HTML.

    Kepadatan: "longgar" untuk ringkasan, "bergaris" untuk Kelola data, "padat" untuk rincian, dan
    "ringan" untuk daftar di dalam kartu. `sudut="bawah"` dipakai di dalam expander.
    `tinggi` (px) membuat tabel bisa digulir; kepalanya tetap terlihat saat isinya digulir.
    """
    bantalan = _bantalan(kolom, _GAYA[kepadatan])
    lebar = _lebar_kolom(kolom, bantalan)
    total = sum(lebar)

    if data:
        badan = gabung(
            Markup("<tr>{}</tr>").format(
                gabung(
                    _sel("td", k.isi(baris), k, jarak, k.kelas)
                    for k, jarak in zip(kolom, bantalan, strict=True)
                )
            )
            for baris in data
        )
    else:
        badan = Markup('<tr><td class="tabel-kosong" colspan="{}">{}</td></tr>').format(
            len(kolom), pesan_kosong
        )

    return Markup(
        '<div class="tabel tabel-{} sudut-{}"{}><table style="min-width:{:.0f}px"><colgroup>{}'
        "</colgroup><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>"
    ).format(
        kepadatan,
        sudut,
        Markup(' style="max-height:{}px"').format(tinggi) if tinggi else "",
        total * 0.85,
        gabung(Markup('<col style="width:{:.4f}%">').format(n / total * 100) for n in lebar),
        gabung(_sel("th", k.judul, k, jarak) for k, jarak in zip(kolom, bantalan, strict=True)),
        badan,
    )


def tabel_interaktif(
    nama: str,
    kolom: Sequence[Kolom],
    data: Sequence[Any],
    *,
    sorot: Callable[[Any], str | None] = lambda baris: None,
    pilih_baris: Callable[[Any], None] | None = None,
    label_baris: Callable[[Any], str] = str,
) -> None:
    """Tabel bergaya "bergaris" yang selnya boleh berisi widget Streamlit.

    `sorot` mengembalikan nama warna latar baris ("primer" atau "peringatan"). Bila `pilih_baris`
    diisi, seluruh baris bisa diklik dan fungsi itu dipanggil dengan datanya.
    """
    bantalan = _bantalan(kolom, _GAYA["bergaris"])
    lebar = _lebar_kolom(kolom, bantalan)
    polos = [replace(k, kelas="") for k in kolom]

    with st.container(key=f"tabel-isi-{nama}", gap=None):
        tampil(
            Markup('<div class="tabel-kepala">{}</div>').format(
                gabung(
                    Markup('<span class="rata-{}" style="{}">{}</span>').format(
                        k.rata, _gaya_sel(n, sum(lebar), jarak), k.judul
                    )
                    for k, n, jarak in zip(polos, lebar, bantalan, strict=True)
                )
            )
        )
        if not data:
            tampil(Markup('<p class="tabel-kosong">Tidak ada data yang cocok.</p>'))
        for nomor, baris in enumerate(data):
            with st.container(key=f"baris-{sorot(baris) or 'polos'}-{nama}-{nomor}", gap=None):
                sel = st.columns(lebar, gap=None, vertical_alignment="center", wrap=False)
                for k, wadah, (kiri, kanan) in zip(kolom, sel, bantalan, strict=True):
                    with wadah:
                        with st.container(key=f"sel-{k.rata}-{nama}-{nomor}-{k.judul}", gap=None):
                            isi = k.isi(baris)
                        if isi is not None:
                            tampil(
                                Markup(
                                    '<div class="sel rata-{} {}" '
                                    'style="padding-left:{}px;padding-right:{}px">{}</div>'
                                ).format(k.rata, k.kelas, kiri, kanan, isi)
                            )
                if pilih_baris:
                    st.button(
                        label_baris(baris),
                        key=f"lapis-{nama}-{nomor}",
                        on_click=pilih_baris,
                        args=(baris,),
                    )


def _gaya_sel(lebar: int, total: int, bantalan: tuple[int, int]) -> str:
    return (
        f"width:{lebar / total * 100:.4f}%;"
        f"padding-left:{bantalan[0]}px;padding-right:{bantalan[1]}px"
    )
