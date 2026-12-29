"""Definisi 12 indikator RIPI (kolom Innovative Polytechnic, target 2029)."""

from dataclasses import dataclass
from enum import StrEnum

TAHUN_TARGET = 2029
"""Tahun target RIPI."""


class Sumber(StrEnum):
    PUBLIKASI_HKI = "Publikasi & HKI"
    PENELITIAN_PENGABDIAN = "Penelitian & Pengabdian"


@dataclass(frozen=True)
class Indikator:
    kode: str
    nama: str
    """Nama pendek untuk dropdown dan tabel."""
    nama_kartu: str
    nama_lengkap: str
    """Nama sesuai dokumen RIPI."""
    target: int
    sumber: Sumber
    hanya_institusi: bool
    """Hanya dihitung di tingkat institusi, tidak per departemen atau prodi."""


def _publikasi(kode: str, nama: str, target: int, *, hanya_institusi: bool = False) -> Indikator:
    return Indikator(kode, nama, nama, nama, target, Sumber.PUBLIKASI_HKI, hanya_institusi)


def _penelitian(
    kode: str, nama: str, target: int, nama_kartu: str, nama_lengkap: str | None = None
) -> Indikator:
    return Indikator(
        kode,
        nama,
        nama_kartu,
        nama_lengkap or nama_kartu,
        target,
        Sumber.PENELITIAN_PENGABDIAN,
        hanya_institusi=True,
    )


DAFTAR_INDIKATOR = [
    _publikasi("LBE4", "Dosen berpublikasi jurnal Q1–Q4", 50),
    _publikasi("LBE5", "Dosen pemilik paten", 50),
    _penelitian("AR1", "Penelitian kemitraan", 40, "Rasio penelitian kemitraan"),
    _publikasi("AR2", "Publikasi jurnal Q1–Q4", 50),
    _publikasi("AR3", "Seminar internasional bereputasi", 50),
    _publikasi("AR4", "Paten + hak cipta per penelitian", 50),
    _penelitian(
        "AR5",
        "Prodi dengan penelitian kerja sama luar negeri",
        50,
        "Rasio prodi dengan penelitian kerja sama institusi luar negeri",
        "Rasio program studi yang melaksanakan penelitian kerja sama dengan institusi luar negeri",
    ),
    _penelitian(
        "AR6",
        "Prodi dengan penelitian tematik",
        60,
        "Rasio prodi yang melaksanakan penelitian tematik",
        "Rasio program studi yang melaksanakan penelitian tematik",
    ),
    _penelitian(
        "AR7",
        "Prodi dengan pengabdian tematik",
        60,
        "Rasio prodi yang melaksanakan pengabdian kepada masyarakat tematik",
        "Rasio program studi yang melaksanakan pengabdian kepada masyarakat tematik",
    ),
    _penelitian(
        "AR8",
        "Prodi dengan pengabdian kerja sama luar negeri",
        30,
        "Rasio prodi dengan pengabdian kerja sama institusi luar negeri",
        "Rasio program studi yang melaksanakan pengabdian kepada masyarakat bekerja sama "
        "dengan institusi luar negeri",
    ),
    _publikasi("AR9", "Research group berpublikasi bereputasi", 60, hanya_institusi=True),
    _penelitian(
        "AR10",
        "Research group dengan penelitian kemitraan atau tematik",
        60,
        "Rasio RG dengan penelitian berbasis kemitraan atau tematik",
        "Rasio research group yang melaksanakan penelitian berbasis kemitraan atau tematik",
    ),
]

_INDIKATOR_PER_KODE = {indikator.kode: indikator for indikator in DAFTAR_INDIKATOR}


def cari_indikator(kode: str) -> Indikator:
    return _INDIKATOR_PER_KODE[kode]


def indikator_dari_sumber(sumber: Sumber) -> list[Indikator]:
    return [indikator for indikator in DAFTAR_INDIKATOR if indikator.sumber == sumber]
