"""Pemilih departemen dan program studi. Pilihannya disimpan di alamat halaman."""

import streamlit as st

from final_project_app.domain.unit import INSTITUSI, KODE_INSTITUSI, Unit, cari_unit, unit_anak
from final_project_app.komponen.html import tampil
from final_project_app.komponen.ikon import ikon
from final_project_app.komponen.pilihan import pilihan_di_alamat
from final_project_app.warna import TEKS_SEKUNDER

KUNCI_DEPARTEMEN = "departemen"
KUNCI_PRODI = "prodi"


def unit_terpilih() -> Unit:
    """Unit yang sedang ditampilkan: prodi, lalu departemen, lalu institusi."""
    parameter = st.query_params
    return (
        cari_unit(parameter.get(KUNCI_PRODI))
        or cari_unit(parameter.get(KUNCI_DEPARTEMEN))
        or INSTITUSI
    )


def parameter_unit() -> dict[str, str]:
    """Pilihan unit untuk dibawa ke halaman lain."""
    return {
        kunci: st.query_params[kunci]
        for kunci in (KUNCI_DEPARTEMEN, KUNCI_PRODI)
        if kunci in st.query_params
    }


def _nama_unit(kode: str, label_semua: str) -> str:
    return cari_unit(kode).nama if kode else label_semua


def lingkup_unit() -> None:
    with st.container(key="lingkup-unit", horizontal=True, vertical_alignment="bottom"):
        tampil(ikon("filter", 16, TEKS_SEKUNDER, 1.333) + "Unit ditampilkan", lebar="content")
        departemen = pilihan_di_alamat(
            "Departemen",
            KUNCI_DEPARTEMEN,
            ["", *(unit.kode for unit in unit_anak(KODE_INSTITUSI))],
            bawaan="",
            nama=lambda kode: _nama_unit(kode, "Semua (institusi)"),
            reset=[KUNCI_PRODI],
        )
        if departemen:
            pilihan_di_alamat(
                "Program studi",
                KUNCI_PRODI,
                ["", *(unit.kode for unit in unit_anak(departemen))],
                bawaan="",
                nama=lambda kode: _nama_unit(kode, "Semua program studi"),
            )
