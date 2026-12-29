"""Capaian indikator: keluaran model dibandingkan dengan target RIPI."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from final_project_app.domain.indikator import Indikator
from final_project_app.domain.unit import Unit
from final_project_app.util.format import format_desimal

Rentang = tuple[float, float]


class Status(StrEnum):
    TERCAPAI = "TERCAPAI"
    TIDAK_TERCAPAI = "TIDAK TERCAPAI"
    MENUNGGU = "MENUNGGU"


@dataclass(frozen=True)
class TitikHistoris:
    tahun: int
    nilai: float
    galat_loocv: float | None = None
    """Selisih nilai nyata dengan tebakan model saat tahun itu tidak ikut dilatih."""


@dataclass(frozen=True)
class TitikProyeksi:
    tahun: int
    nilai: float
    ci: Rentang
    """Selang keyakinan 95%."""
    pi: Rentang | None = None
    """Selang prediksi 95%."""


@dataclass(frozen=True)
class Deret:
    """Keluaran model untuk satu indikator di satu unit."""

    kemiringan: float
    """Perubahan rata-rata, poin per tahun. Pada regresi linear sama dengan slope."""
    historis: tuple[TitikHistoris, ...]
    proyeksi: tuple[TitikProyeksi, ...]


@dataclass(frozen=True)
class Capaian:
    """Satu indikator beserta hasil hitungnya. `deret` kosong bila belum tersedia untuk unit itu."""

    indikator: Indikator
    deret: Deret | None

    @property
    def tersedia(self) -> bool:
        return self.deret is not None

    @property
    def proyeksi(self) -> float:
        """Proyeksi 2029 dalam persen."""
        return self.deret.proyeksi[-1].nilai

    @property
    def ketercapaian(self) -> float:
        """Proyeksi dibagi target, dalam persen."""
        return self.proyeksi / self.indikator.target * 100

    @property
    def selisih(self) -> float:
        """Proyeksi dikurangi target, dalam poin."""
        return self.proyeksi - self.indikator.target

    @property
    def status(self) -> Status:
        if not self.tersedia:
            return Status.MENUNGGU
        return Status.TERCAPAI if self.selisih >= 0 else Status.TIDAK_TERCAPAI

    @property
    def tercapai(self) -> bool:
        return self.status == Status.TERCAPAI


@dataclass(frozen=True)
class CapaianUnit:
    unit: Unit
    capaian: Capaian
    dosen_aktif: int
    """Pada tahun data terakhir."""


@dataclass(frozen=True)
class Narasi:
    """Kalimat khusus satu indikator di tingkat institusi."""

    ringkasan: str
    judul_grafik: str


def paling_jauh_dari_target(daftar: Sequence[Capaian]) -> Capaian | None:
    tersedia = [capaian for capaian in daftar if capaian.tersedia]
    return min(tersedia, key=lambda capaian: capaian.ketercapaian, default=None)


def teks_selisih(selisih: float) -> str:
    """-7.22 menjadi "kurang 7,2 poin" dan 7.1 menjadi "lewat 7,1 poin"."""
    return f"{'kurang' if selisih < 0 else 'lewat'} {format_desimal(abs(selisih), 1)} poin"


def teks_rentang(rentang: Rentang) -> str:
    """(23.52, 44.57) menjadi "23,52–44,57". Batas 0 dan 100 ditulis tanpa desimal."""
    return "–".join(str(int(n)) if n in (0, 100) else format_desimal(n) for n in rentang)
