"""Pintu data halaman Kelola data. Ganti isi fungsi ini saat data asli siap."""

from final_project_app.data.contoh import kelola_data as contoh
from final_project_app.domain.kelola_data import (
    DataDosen,
    DataSkema,
    DataSusunanRg,
    DokumenSk,
    HasilBacaSk,
    RiwayatProses,
)


def ambil_riwayat_proses() -> list[RiwayatProses]:
    return contoh.RIWAYAT_PROSES


def ambil_dosen() -> DataDosen:
    return contoh.DOSEN


def ambil_susunan_rg() -> DataSusunanRg:
    return contoh.SUSUNAN_RG


def ambil_skema() -> DataSkema:
    return contoh.SKEMA


def ambil_dokumen_sk() -> list[DokumenSk]:
    return contoh.DOKUMEN_SK


def ambil_hasil_baca_sk() -> HasilBacaSk:
    return contoh.HASIL_BACA_SK
