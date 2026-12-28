"""Susunan unit PENS: institusi, departemen, lalu program studi."""

from dataclasses import dataclass
from typing import Literal

Jenjang = Literal["institusi", "departemen", "prodi"]

KODE_INSTITUSI = "PENS"


@dataclass(frozen=True)
class Unit:
    kode: str
    nama: str
    jenjang: Jenjang
    kode_induk: str | None
    dosen_aktif_2025: int


def _departemen(kode: str, nama: str, dosen: int) -> Unit:
    return Unit(kode, nama, "departemen", KODE_INSTITUSI, dosen)


def _prodi(kode_induk: str, kode: str, nama: str, dosen: int) -> Unit:
    return Unit(kode, nama, "prodi", kode_induk, dosen)


INSTITUSI = Unit(KODE_INSTITUSI, "Politeknik Elektronika Negeri Surabaya", "institusi", None, 239)

DAFTAR_UNIT = [
    INSTITUSI,
    _departemen("TE", "Teknik Elektro", 101),
    _departemen("DTIK", "Teknik Informatika & Komputer", 63),
    _departemen("TME", "Teknik Mekanika & Energi", 29),
    _departemen("TMK", "Teknologi Multimedia Kreatif", 46),
    _prodi("TE", "D3TeknikElektroIndustri", "D3 Teknik Elektro Industri", 11),
    _prodi("TE", "D3TeknikElektronika", "D3 Teknik Elektronika", 13),
    _prodi("TE", "D3TeknikTelekomunikasi", "D3 Teknik Telekomunikasi", 7),
    _prodi("TE", "S2TeknikElektronika", "S2 Teknik Elektronika", 5),
    _prodi("TE", "S3SistemSiberFisik", "S3 Sistem Siber Fisik", 6),
    _prodi("TE", "STrTeknikElektroIndustri", "STr Teknik Elektro Industri", 13),
    _prodi("TE", "STrTeknikElektronika", "STr Teknik Elektronika", 16),
    _prodi("TE", "STrTeknikTelekomunikasi", "STr Teknik Telekomunikasi", 10),
    _prodi("TE", "STrTeknologiRekayasaInternet", "STr Teknologi Rekayasa Internet", 9),
    _prodi("TE", "STrTeknologiRekayasaKeselamatanK3", "STr Teknologi Rekayasa Keselamatan (K3)", 5),
    _prodi("TE", "STrLJPJJTeknikTelekomunikasi", "STrLJPJJ Teknik Telekomunikasi", 0),
    _prodi("TE", "STrPJJTeknikTelekomunikasi", "STrPJJ Teknik Telekomunikasi", 4),
    _prodi("DTIK", "D3TeknikInformatika", "D3 Teknik Informatika", 9),
    _prodi("DTIK", "D3PJJTeknikInformatika", "D3PJJ Teknik Informatika", 5),
    _prodi("DTIK", "D3PSDKULATeknikInformatika", "D3PSDKU-LA Teknik Informatika", 6),
    _prodi("DTIK", "D3PSDKUSMTeknikInformatika", "D3PSDKU-SM Teknik Informatika", 7),
    _prodi("DTIK", "S2KeamananSiber", "S2 Keamanan Siber", 5),
    _prodi("DTIK", "S2TeknikInformatika", "S2 Teknik Informatika", 5),
    _prodi("DTIK", "STrSainsDataTerapan", "STr Sains Data Terapan", 6),
    _prodi("DTIK", "STrTeknikInformatika", "STr Teknik Informatika", 10),
    _prodi("DTIK", "STrTeknikKomputer", "STr Teknik Komputer", 13),
    _prodi("TME", "STrSistemPembangkitEnergi", "STr Sistem Pembangkit Energi", 13),
    _prodi("TME", "STrTeknikMekatronika", "STr Teknik Mekatronika", 11),
    _prodi(
        "TME",
        "STrTeknologiRekayasaPerancanganManufaktur",
        "STr Teknologi Rekayasa Perancangan Manufaktur",
        5,
    ),
    _prodi("TMK", "D3MultimediaBroadcasting", "D3 Multimedia Broadcasting", 7),
    _prodi("TMK", "D3PSDKULAMultimediaBroadcasting", "D3PSDKU-LA Multimedia Broadcasting", 7),
    _prodi("TMK", "D3PSDKUSMMultimediaBroadcasting", "D3PSDKU-SM Multimedia Broadcasting", 4),
    _prodi("TMK", "STrBisnisDigital", "STr Bisnis Digital", 5),
    _prodi("TMK", "STrTeknologiGame", "STr Teknologi Game", 14),
    _prodi("TMK", "STrTeknologiRekayasaMultimedia", "STr Teknologi Rekayasa Multimedia", 8),
]

_UNIT_PER_KODE = {unit.kode: unit for unit in DAFTAR_UNIT}


def cari_unit(kode: str | None) -> Unit | None:
    return _UNIT_PER_KODE.get(kode)


def unit_anak(kode_induk: str) -> list[Unit]:
    """Departemen di bawah institusi, atau program studi di bawah satu departemen."""
    return [unit for unit in DAFTAR_UNIT if unit.kode_induk == kode_induk]
