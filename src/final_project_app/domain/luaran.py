"""Bentuk data dan penyaringan luaran: publikasi, HKI, dan research group."""

from dataclasses import dataclass

from final_project_app.domain.kpi import Kpi


@dataclass(frozen=True)
class Publikasi:
    tahun: int
    judul: str
    jenis: str
    terbitan: str
    dosen: str
    """Nama yang ditampilkan, misalnya "A, B +2"."""
    semua_dosen: str
    """Nama lengkap semua dosen, dipakai saat mencari."""


@dataclass(frozen=True)
class DataPublikasi:
    kpi: list[Kpi]
    per_tahun: dict[str, dict[int, int]]
    """Banyaknya publikasi tiap jenis setiap tahun."""
    daftar: list[Publikasi]


@dataclass(frozen=True)
class Hki:
    tahun: int
    judul: str
    kategori: str
    sumber: str
    inventor: str
    """Nama yang ditampilkan, misalnya "A, B +2"."""
    semua_inventor: str
    """Nama lengkap semua dosen, dipakai saat mencari."""


@dataclass(frozen=True)
class DataHki:
    kpi: list[Kpi]
    per_tahun: dict[str, dict[int, int]]
    """Banyaknya HKI tiap jenis setiap tahun."""
    daftar: list[Hki]


@dataclass(frozen=True)
class ResearchGroup:
    no: int
    nama: str
    tahun_berdiri: int


@dataclass(frozen=True)
class DataResearchGroup:
    kpi: list[Kpi]
    ar9_per_tahun: dict[int, float]
    """Nilai AR9 dalam persen."""
    daftar: list[ResearchGroup]


@dataclass(frozen=True)
class FilterLuaran:
    """Dipakai bersama oleh tab Publikasi dan tab HKI."""

    kata_kunci: str
    tahun_awal: int
    tahun_akhir: int

    def cocok_teks(self, *teks: str) -> bool:
        kunci = self.kata_kunci.strip().lower()
        return any(kunci in item.lower() for item in teks)

    def cocok_tahun(self, tahun: int) -> bool:
        return self.tahun_awal <= tahun <= self.tahun_akhir
