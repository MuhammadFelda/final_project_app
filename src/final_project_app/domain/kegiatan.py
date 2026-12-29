"""Bentuk data dan penyaringan kegiatan penelitian serta pengabdian."""

from collections.abc import Sequence
from dataclasses import dataclass

from final_project_app.domain.periode import Periode

PENELITIAN = "Penelitian"
PENGABDIAN = "Pengabdian"


@dataclass(frozen=True)
class Kegiatan:
    tahun: int
    judul: str
    jenis: str
    skema: str
    ketua: str
    prodi_ketua: str = ""
    """Kosong berarti nama ketua belum tertaut ke data dosen."""


@dataclass(frozen=True)
class KegiatanTahunan:
    tahun: int
    penelitian: int
    pengabdian: int


@dataclass(frozen=True)
class DataKegiatan:
    per_tahun: list[KegiatanTahunan]
    jumlah_skema: int
    skema_terbanyak: list[tuple[str, int]]
    dosen_ketua: int
    """Banyaknya dosen berbeda yang menjadi ketua."""
    ketua_belum_tertaut: int
    """Banyaknya kegiatan yang nama ketuanya belum tertaut ke data dosen."""
    daftar: list[Kegiatan]
    contoh: bool = False
    """Benar bila angkanya hanya contoh. Beranda dan halaman Kegiatan menampilkan keterangannya."""

    @property
    def penelitian(self) -> int:
        return sum(tahun.penelitian for tahun in self.per_tahun)

    @property
    def pengabdian(self) -> int:
        return sum(tahun.pengabdian for tahun in self.per_tahun)

    @property
    def total(self) -> int:
        return self.penelitian + self.pengabdian

    @property
    def persen_tertaut(self) -> float:
        return (1 - self.ketua_belum_tertaut / self.total) * 100 if self.total else 0.0

    @property
    def periode(self) -> Periode:
        if not self.per_tahun:
            return Periode(2020, 2025)
        return Periode(self.per_tahun[0].tahun, self.per_tahun[-1].tahun)


@dataclass(frozen=True)
class FilterKegiatan:
    """`None` berarti semua."""

    kata_kunci: str = ""
    jenis: str | None = None
    tahun: tuple[int, int] | None = None
    """Tahun awal dan akhir."""
    skema: str | None = None
    hanya_belum_tertaut: bool = False

    def cocok(self, kegiatan: Kegiatan) -> bool:
        kunci = self.kata_kunci.strip().lower()
        return (
            kunci in f"{kegiatan.judul} {kegiatan.ketua}".lower()
            and self.jenis in (None, kegiatan.jenis)
            and (self.tahun is None or self.tahun[0] <= kegiatan.tahun <= self.tahun[1])
            and self.skema in (None, kegiatan.skema)
            and not (self.hanya_belum_tertaut and kegiatan.prodi_ketua)
        )


def saring_kegiatan(daftar: Sequence[Kegiatan], saringan: FilterKegiatan) -> list[Kegiatan]:
    return [kegiatan for kegiatan in daftar if saringan.cocok(kegiatan)]
