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


def _departemen(kode: str, nama: str) -> Unit:
    return Unit(kode, nama, "departemen", KODE_INSTITUSI)


def _prodi(kode_induk: str, kode: str, nama: str) -> Unit:
    return Unit(kode, nama, "prodi", kode_induk)


INSTITUSI = Unit(KODE_INSTITUSI, "Politeknik Elektronika Negeri Surabaya", "institusi", None)

DAFTAR_UNIT = [
    INSTITUSI,
    _departemen("TE", "Teknik Elektro"),
    _departemen("DTIK", "Teknik Informatika & Komputer"),
    _departemen("TME", "Teknik Mekanika & Energi"),
    _departemen("TMK", "Teknologi Multimedia Kreatif"),
    _prodi("TE", "D3TeknikElektroIndustri", "D3 Teknik Elektro Industri"),
    _prodi("TE", "D3TeknikElektronika", "D3 Teknik Elektronika"),
    _prodi("TE", "D3TeknikTelekomunikasi", "D3 Teknik Telekomunikasi"),
    _prodi("TE", "S2TeknikElektronika", "S2 Teknik Elektronika"),
    _prodi("TE", "S3SistemSiberFisik", "S3 Sistem Siber Fisik"),
    _prodi("TE", "STrTeknikElektroIndustri", "STr Teknik Elektro Industri"),
    _prodi("TE", "STrTeknikElektronika", "STr Teknik Elektronika"),
    _prodi("TE", "STrTeknikTelekomunikasi", "STr Teknik Telekomunikasi"),
    _prodi("TE", "STrTeknologiRekayasaInternet", "STr Teknologi Rekayasa Internet"),
    _prodi("TE", "STrTeknologiRekayasaKeselamatanK3", "STr Teknologi Rekayasa Keselamatan (K3)"),
    _prodi("TE", "STrLJPJJTeknikTelekomunikasi", "STrLJPJJ Teknik Telekomunikasi"),
    _prodi("TE", "STrPJJTeknikTelekomunikasi", "STrPJJ Teknik Telekomunikasi"),
    _prodi("DTIK", "D3TeknikInformatika", "D3 Teknik Informatika"),
    _prodi("DTIK", "D3PJJTeknikInformatika", "D3PJJ Teknik Informatika"),
    _prodi("DTIK", "D3PSDKULATeknikInformatika", "D3PSDKU-LA Teknik Informatika"),
    _prodi("DTIK", "D3PSDKUSMTeknikInformatika", "D3PSDKU-SM Teknik Informatika"),
    _prodi("DTIK", "S2KeamananSiber", "S2 Keamanan Siber"),
    _prodi("DTIK", "S2TeknikInformatika", "S2 Teknik Informatika"),
    _prodi("DTIK", "STrSainsDataTerapan", "STr Sains Data Terapan"),
    _prodi("DTIK", "STrTeknikInformatika", "STr Teknik Informatika"),
    _prodi("DTIK", "STrTeknikKomputer", "STr Teknik Komputer"),
    _prodi("TME", "STrSistemPembangkitEnergi", "STr Sistem Pembangkit Energi"),
    _prodi("TME", "STrTeknikMekatronika", "STr Teknik Mekatronika"),
    _prodi(
        "TME",
        "STrTeknologiRekayasaPerancanganManufaktur",
        "STr Teknologi Rekayasa Perancangan Manufaktur",
    ),
    _prodi("TMK", "D3MultimediaBroadcasting", "D3 Multimedia Broadcasting"),
    _prodi("TMK", "D3PSDKULAMultimediaBroadcasting", "D3PSDKU-LA Multimedia Broadcasting"),
    _prodi("TMK", "D3PSDKUSMMultimediaBroadcasting", "D3PSDKU-SM Multimedia Broadcasting"),
    _prodi("TMK", "STrBisnisDigital", "STr Bisnis Digital"),
    _prodi("TMK", "STrTeknologiGame", "STr Teknologi Game"),
    _prodi("TMK", "STrTeknologiRekayasaMultimedia", "STr Teknologi Rekayasa Multimedia"),
]

_UNIT_PER_KODE = {unit.kode: unit for unit in DAFTAR_UNIT}


def cari_unit(kode: str | None) -> Unit | None:
    return _UNIT_PER_KODE.get(kode)


def unit_anak(kode_induk: str) -> list[Unit]:
    """Departemen di bawah institusi, atau program studi di bawah satu departemen."""
    return [unit for unit in DAFTAR_UNIT if unit.kode_induk == kode_induk]
