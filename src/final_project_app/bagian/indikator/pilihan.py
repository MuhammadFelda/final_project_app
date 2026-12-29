"""Pilihan indikator dan sumber data yang dipakai ketiga halaman indikator."""

from collections.abc import Callable, Sequence

import streamlit as st

from final_project_app.domain.indikator import (
    DAFTAR_INDIKATOR,
    Indikator,
    Sumber,
    cari_indikator,
    indikator_dari_sumber,
)
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pilihan import pilihan_di_alamat, segmen, ubah_alamat

KUNCI_INDIKATOR = "indikator"
KUNCI_SUMBER = "sumber"
SEMUA_SUMBER = "Semua"

INDIKATOR_AWAL = {Sumber.PUBLIKASI_HKI: "LBE4", Sumber.PENELITIAN_PENGABDIAN: "AR5"}
"""Indikator yang ditampilkan pertama kali saat sumber data dipilih."""

KETERANGAN = {
    SEMUA_SUMBER: "12 indikator, urut nomor RIPI",
    Sumber.PUBLIKASI_HKI: "6 indikator dari data publikasi (SINTA) dan HKI (P3M)",
    Sumber.PENELITIAN_PENGABDIAN: "6 indikator dari data kegiatan penelitian dan pengabdian",
}


def indikator_terpilih() -> Indikator:
    kode = st.query_params.get(KUNCI_INDIKATOR)
    dikenal = any(indikator.kode == kode for indikator in DAFTAR_INDIKATOR)
    return cari_indikator(kode if dikenal else INDIKATOR_AWAL[Sumber.PUBLIKASI_HKI])


def pilih_indikator(indikator: Indikator, lebar: int) -> None:
    """Dropdown indikator. Isinya hanya indikator dari sumber data yang sama."""
    pilihan_di_alamat(
        "Indikator",
        KUNCI_INDIKATOR,
        [pilihan.kode for pilihan in indikator_dari_sumber(indikator.sumber)],
        bawaan=indikator.kode,
        nama=lambda kode: f"{kode} · {cari_indikator(kode).nama}",
        lebar=lebar,
    )


def pilih_sumber_indikator(indikator: Indikator) -> None:
    """Berganti sumber data berarti berganti ke indikator pertama dari sumber itu."""
    kunci = "sumber-indikator"

    def ganti() -> None:
        ubah_alamat(KUNCI_INDIKATOR, INDIKATOR_AWAL[st.session_state[kunci]])

    st.session_state[kunci] = indikator.sumber
    _pilih_sumber("Sumber indikator", list(Sumber), kunci, on_change=ganti)


def sumber_terpilih(opsi: Sequence[str]) -> str:
    """Sumber data yang sedang aktif di alamat halaman, atau opsi pertama sebagai bawaan."""
    sumber = st.query_params.get(KUNCI_SUMBER)
    return sumber if sumber in opsi else opsi[0]


def pilih_sumber(opsi: Sequence[str], saat_berganti: Callable[[], None]) -> str:
    """Pilihan sumber data yang disimpan di alamat halaman. Isi pertama `opsi` jadi bawaannya."""
    kunci = "saring-sumber"

    def ganti() -> None:
        ubah_alamat(KUNCI_SUMBER, st.session_state[kunci], opsi[0])
        saat_berganti()

    st.session_state[kunci] = sumber_terpilih(opsi)
    return _pilih_sumber("Sumber data", opsi, kunci, on_change=ganti)


def _pilih_sumber(label: str, opsi: list[str], kunci: str, **pilihan) -> str:
    with st.container(key=f"baris-{kunci}", horizontal=True, vertical_alignment="center"):
        terpilih = segmen(label, opsi, kunci, format_func=_label_sumber, **pilihan)
        tampil(teks(KETERANGAN[terpilih], "t-kecil redup"), lebar="content")
    return terpilih


def _label_sumber(sumber: str) -> str:
    if sumber == SEMUA_SUMBER:
        return f"{sumber} · {len(DAFTAR_INDIKATOR)}"
    return f"{sumber} · {len(indikator_dari_sumber(sumber))}"
