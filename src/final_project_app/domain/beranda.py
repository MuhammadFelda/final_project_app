"""Bentuk data halaman Beranda."""

from dataclasses import dataclass

from final_project_app.domain.indikator import Sumber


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

    kegiatan: dict[int, int]
    publikasi: dict[int, int]
    hki: dict[int, int]


@dataclass(frozen=True)
class StatusIndikator:
    kode: str
    nama: str
    tercapai: bool
    keterangan: str
    """Teks di dalam label status, misalnya "47,1% · target 40%"."""


@dataclass(frozen=True)
class DataBeranda:
    jumlah_kegiatan: int
    jumlah_publikasi: int
    jumlah_hki: int
    jumlah_indikator: int
    tercapai: dict[Sumber, int]
    """Banyaknya indikator yang diproyeksikan tercapai, per sumber data."""
    tahap: list[Tahap]
    tren: TrenTahunan
    publikasi_hki: list[StatusIndikator]
    penelitian_pengabdian: list[StatusIndikator]
