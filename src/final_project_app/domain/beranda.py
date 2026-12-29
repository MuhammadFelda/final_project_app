"""Bentuk data halaman Beranda."""

from dataclasses import dataclass

from final_project_app.domain.capaian import Capaian
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.kegiatan import DataKegiatan


@dataclass(frozen=True)
class Tahap:
    """Satu kartu pada alur kegiatan, luaran, lalu capaian."""

    id: str
    label: str
    judul: str
    metrik: tuple[tuple[str, str], ...]
    """Pasangan label dan nilai."""
    catatan: str
    tautan: str
    halaman: str
    modul: str


@dataclass(frozen=True)
class TrenTahunan:
    """Jumlah per tahun."""

    penelitian: dict[int, int]
    pengabdian: dict[int, int]
    publikasi: dict[int, int]
    hki: dict[int, int]


@dataclass(frozen=True)
class DataBeranda:
    kegiatan: DataKegiatan
    jumlah_publikasi: int
    jumlah_hki: int
    jumlah_indikator: int
    tercapai: dict[Sumber, int]
    """Banyaknya indikator yang diproyeksikan tercapai, per sumber data."""
    tahap: list[Tahap]
    tren: TrenTahunan
    capaian: dict[Sumber, list[Capaian]]
    """Capaian tiap sumber data, urut nomor RIPI."""
