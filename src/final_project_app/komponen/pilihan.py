"""Widget pilihan yang dipakai lebih dari satu halaman."""

from collections.abc import Callable, Mapping, Sequence

import streamlit as st

from final_project_app.komponen.html import tampil, teks

KUNCI_TAB = "bagian"
"""Nama tab yang terbuka, dipakai di alamat halaman dan di session_state."""


def pilihan_di_alamat(
    label: str,
    kunci: str,
    opsi: Sequence[str],
    *,
    bawaan: str,
    nama: Callable[[str], str] = str,
    lebar: int = 300,
    reset: Sequence[str] = (),
) -> str:
    """Dropdown yang pilihannya disimpan di alamat halaman, misalnya `?indikator=AR4`.

    Pilihan tetap ada saat halaman dimuat ulang dan bisa dibagikan lewat tautan. Nilai `bawaan`
    tidak ditulis di alamat. `reset` berisi kunci lain yang dihapus saat pilihan ini berubah.
    """
    kunci_widget = f"pilih-{kunci}"

    def simpan() -> None:
        ubah_alamat(kunci, st.session_state[kunci_widget], bawaan)
        for lain in reset:
            st.query_params.pop(lain, None)

    terpilih = st.query_params.get(kunci, bawaan)
    st.session_state[kunci_widget] = terpilih if terpilih in opsi else bawaan
    return st.selectbox(
        label,
        opsi,
        key=kunci_widget,
        format_func=nama,
        on_change=simpan,
        width=lebar,
        filter_mode=None,
    )


def ubah_alamat(kunci: str, nilai: str, bawaan: str = "") -> None:
    if nilai == bawaan:
        st.query_params.pop(kunci, None)
    else:
        st.query_params[kunci] = nilai


def segmen(label: str, opsi: Sequence, key: str, **pilihan):
    """Tombol berjajar dengan label di kirinya. Selalu ada satu yang terpilih."""
    tampil(teks(label, "t-kecil redup"), lebar="content")
    return st.segmented_control(
        label, opsi, key=key, required=True, label_visibility="collapsed", **pilihan
    )


def expander(
    judul: str,
    catatan: str,
    key: str,
    *,
    judul_terbuka: str | None = None,
    terbuka: bool = False,
    ringkas: bool = False,
):
    """Bagian yang bisa dibuka dan ditutup, dengan catatan abu-abu di kanan judul."""
    kunci = f"expander-{'ringkas' if ringkas else 'biasa'}-{key}"
    if judul_terbuka and st.session_state.get(kunci, terbuka):
        judul = judul_terbuka
    return st.expander(
        f"{judul} :gray[{catatan}]",
        expanded=terbuka,
        key=kunci,
        on_change="rerun" if judul_terbuka else "ignore",
    )


def tab_halaman(isi: Mapping[str, Callable[[], None]]) -> None:
    """Tab yang tersimpan di alamat halaman. Hanya isi tab yang terbuka yang dijalankan."""
    for tab, tampilkan in zip(
        st.tabs(list(isi), key=KUNCI_TAB, bind="query-params"), isi.values(), strict=True
    ):
        if tab.open:
            with tab:
                tampilkan()
