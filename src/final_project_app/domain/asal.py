"""Bentuk data tentang asal angka Publikasi & HKI."""

from dataclasses import dataclass


@dataclass(frozen=True)
class LogPembersihan:
    """Jumlah baris sebelum dan sesudah satu aturan pembersihan."""

    data: str
    aturan: str
    sebelum: int
    sesudah: int


@dataclass(frozen=True)
class KecocokanModel:
    kode: str
    kemiringan: float
    r2: float
    mae: float
    rmse: float


@dataclass(frozen=True)
class RingkasanLuaran:
    paten: int
    hak_cipta: int
    dosen_paling_sedikit: int
    """Dosen aktif pada tahun yang paling sedikit."""
    dosen_paling_banyak: int
    persen_publikasi_tertaut: float
    persen_hki_tertaut: float
