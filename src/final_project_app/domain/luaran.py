"""Bentuk data dan penyaringan luaran: publikasi, HKI, dan research group."""

from dataclasses import dataclass

from final_project_app.domain.kpi import Kpi

TAHUN_AWAL, TAHUN_AKHIR = 2020, 2025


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
class PublikasiTahunan:
    tahun: int
    jurnal: int
    seminar: int
    lainnya: int


@dataclass(frozen=True)
class DataPublikasi:
    kpi: list[Kpi]
    per_tahun: list[PublikasiTahunan]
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
    per_kategori: list[tuple[str, int]]
    daftar: list[Hki]


@dataclass(frozen=True)
class ResearchGroup:
    no: int
    nama: str
    fokus: str
    dasar: str
    status: str


@dataclass(frozen=True)
class DataResearchGroup:
    kpi: list[Kpi]
    capaian_ar9: list[tuple[int, float]]
    """Tahun dan nilai AR9 dalam persen."""
    daftar: list[ResearchGroup]


@dataclass(frozen=True)
class FilterLuaran:
    """Dipakai bersama oleh ketiga tab di halaman Publikasi & HKI."""

    kata_kunci: str = ""
    tahun_awal: int = TAHUN_AWAL
    tahun_akhir: int = TAHUN_AKHIR

    def cocok_teks(self, *teks: str) -> bool:
        kunci = self.kata_kunci.strip().lower()
        return any(kunci in item.lower() for item in teks)

    def cocok_tahun(self, tahun: int) -> bool:
        return self.tahun_awal <= tahun <= self.tahun_akhir
