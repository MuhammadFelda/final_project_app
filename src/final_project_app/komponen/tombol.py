"""Tombol.

Streamlit memberi kelas CSS `st-key-<key>` pada setiap widget. Awalan key di file ini menentukan
gaya tombol di gaya/widget.css.
"""

from collections.abc import Callable

import streamlit as st

from final_project_app.komponen.pesan import BELUM_TERSEDIA

_JENIS = {"utama": "primary", "garis": "secondary", "netral": "tertiary"}


def tombol(
    label: str,
    key: str,
    *,
    varian: str = "utama",
    ukuran: str = "sedang",
    ikon: str | None = None,
    **pilihan,
) -> bool:
    """Tombol sesuai Figma.

    Varian: "utama" (biru), "garis" (tepi biru), "netral" (tepi abu-abu). Ukuran: "sedang",
    "kecil", atau "mini". `pilihan` diteruskan ke `st.button`.
    """
    return st.button(
        label,
        key=f"tombol-{ukuran}-{f'ikon-{ikon}-' if ikon else ''}{key}",
        type=_JENIS[varian],
        **pilihan,
    )


def tombol_unduh(label: str, key: str, pesan: str, **pilihan) -> None:
    """Tombol unduh. Berkasnya belum dibuat, jadi baru menampilkan pesan."""
    if tombol(label, f"unduh-{key}", **pilihan):
        st.toast(pesan)


def tombol_menyusul(label: str, key: str, **pilihan) -> None:
    """Tombol dari Figma yang fungsinya belum dibuat."""
    if tombol(label, f"menyusul-{key}", **pilihan):
        st.toast(BELUM_TERSEDIA)


def chip_saring(
    label: str, key: str, *, aktif: bool, warna: str = "netral", saat_klik: Callable[[], None]
) -> None:
    """Chip yang bisa ditekan untuk menyaring daftar. `warna` sama dengan warna `chip`."""
    st.button(
        label, key=f"chip-{'primer' if aktif else warna}-{key}", on_click=saat_klik, width="content"
    )


def tombol_formulir(label: str, key: str, *, varian: str = "utama", **pilihan) -> bool:
    """Tombol kirim di dalam `st.form`."""
    return st.form_submit_button(label, key=f"tombol-kecil-{key}", type=_JENIS[varian], **pilihan)
