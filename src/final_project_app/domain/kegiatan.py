"""Bentuk data dan penyaringan kegiatan penelitian serta pengabdian."""

from collections.abc import Sequence
from dataclasses import dataclass

from final_project_app.domain.kpi import Kpi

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
class DataKegiatan:
    total: int
    jumlah_skema: int
    ketua_belum_tertaut: int
    kpi: list[Kpi]
    per_tahun: list[tuple[int, int, int]]
    """Tahun, jumlah penelitian, jumlah pengabdian."""
    skema_terbanyak: list[tuple[str, int]]
    daftar: list[Kegiatan]


@dataclass(frozen=True)
class FilterKegiatan:
    """`None` berarti semua."""

    kata_kunci: str = ""
    jenis: str | None = None
    tahun: int | None = None
    skema: str | None = None
    hanya_belum_tertaut: bool = False

    def cocok(self, kegiatan: Kegiatan) -> bool:
        kunci = self.kata_kunci.strip().lower()
        return (
            kunci in f"{kegiatan.judul} {kegiatan.ketua}".lower()
            and self.jenis in (None, kegiatan.jenis)
            and self.tahun in (None, kegiatan.tahun)
            and self.skema in (None, kegiatan.skema)
            and not (self.hanya_belum_tertaut and kegiatan.prodi_ketua)
        )


def saring_kegiatan(daftar: Sequence[Kegiatan], saringan: FilterKegiatan) -> list[Kegiatan]:
    return [kegiatan for kegiatan in daftar if saringan.cocok(kegiatan)]
