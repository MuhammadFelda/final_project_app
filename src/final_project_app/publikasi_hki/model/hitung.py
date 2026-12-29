"""Menghitung nilai indikator tiap departemen dan prodi, beserta regresinya.

Notebook hanya menyimpan angka institusi. Rumus di sini sama dengan yang dipakai notebook, hanya
datanya dibatasi ke luaran dosen di unit itu.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

T_KRITIS = {
    2: 4.302653,
    3: 3.182446,
    4: 2.776445,
    5: 2.570582,
    6: 2.446912,
    7: 2.364624,
    8: 2.306004,
    9: 2.262157,
    10: 2.228139,
    11: 2.200985,
    12: 2.178813,
}
"""Nilai t dua arah 95% menurut derajat bebas, yaitu banyaknya tahun dikurangi dua."""


@dataclass(frozen=True)
class Luaran:
    """Satu publikasi, HKI, atau penelitian yang sudah ditautkan ke dosen."""

    tahun: int
    jenis: str
    dosen: frozenset[int]


@dataclass(frozen=True)
class DataUnit:
    """Semua luaran, dan nomor dosen yang aktif di unit itu tiap tahun."""

    publikasi: Sequence[Luaran]
    hki: Sequence[Luaran]
    penelitian: Sequence[Luaran]
    dosen: frozenset[int]
    aktif: dict[int, frozenset[int]]


@dataclass(frozen=True)
class Regresi:
    slope: float
    intercept: float
    r2: float
    mae: float
    rmse: float
    galat_loocv: tuple[float, ...]
    proyeksi: tuple[tuple[float, float, float, float, float], ...]
    """Nilai, batas CI 95%, lalu batas PI 95% untuk setiap tahun proyeksi."""


def adalah_paten(jenis: str) -> bool:
    return "paten" in jenis.lower()


def adalah_paten_atau_hak_cipta(jenis: str) -> bool:
    return adalah_paten(jenis) or "hak cipta" in jenis.lower()


def nilai_unit(data: DataUnit) -> dict[str, list[float]]:
    """Nilai LBE4, LBE5, AR2, AR3, dan AR4 dalam persen, satu angka per tahun."""
    per_tahun = [_nilai_setahun(data, tahun) for tahun in sorted(data.aktif)]
    return {kode: [nilai[kode] for nilai in per_tahun] for kode in per_tahun[0]}


def _nilai_setahun(data: DataUnit, tahun: int) -> dict[str, float]:
    def milik_unit(daftar: Sequence[Luaran]) -> list[Luaran]:
        return [item for item in daftar if item.tahun == tahun and item.dosen & data.dosen]

    publikasi, hki = milik_unit(data.publikasi), milik_unit(data.hki)
    jurnal = [item for item in publikasi if item.jenis == "jurnal"]
    paten = [item for item in hki if adalah_paten(item.jenis)]
    aktif = data.aktif[tahun]
    return {
        "LBE4": _persen(len(_dosen_dari(jurnal) & aktif), len(aktif)),
        "LBE5": _persen(len(_dosen_dari(paten) & aktif), len(aktif)),
        "AR2": _persen(len(jurnal), len(publikasi)),
        "AR3": _persen(sum(item.jenis == "seminar" for item in publikasi), len(publikasi)),
        "AR4": _persen(
            sum(adalah_paten_atau_hak_cipta(item.jenis) for item in hki),
            len(milik_unit(data.penelitian)),
        ),
    }


def _dosen_dari(daftar: Sequence[Luaran]) -> frozenset[int]:
    return frozenset().union(*(item.dosen for item in daftar))


def _persen(bagian: int, semua: int) -> float:
    return min(100.0, bagian / semua * 100) if semua else 0.0


def galat_loocv(nilai: Sequence[float]) -> tuple[float, ...]:
    """Nilai nyata dikurangi tebakan model yang dilatih tanpa tahun itu.

    Tebakannya dibatasi 0–100%, sama seperti di notebook.
    """
    x, y = np.arange(len(nilai)), np.array(nilai, dtype=float)
    tebakan = [np.polyval(np.polyfit(np.delete(x, i), np.delete(y, i), 1), x[i]) for i in x]
    return tuple(float(galat) for galat in y - np.clip(tebakan, 0, 100))


def regresi(nilai: Sequence[float], jumlah_proyeksi: int) -> Regresi:
    """Regresi linear dengan X = 0 pada tahun pertama. Proyeksi dibatasi 0–100%."""
    n = len(nilai)
    x, y = np.arange(n), np.array(nilai, dtype=float)
    slope, intercept = np.polyfit(x, y, 1)
    sisa = y - (slope * x + intercept)
    ragam_x = float(np.sum((x - x.mean()) ** 2))
    ragam_y = float(np.sum((y - y.mean()) ** 2))
    galat_baku = float(np.sqrt(np.sum(sisa**2) / (n - 2)))

    proyeksi = []
    for x_baru in range(n, n + jumlah_proyeksi):
        tengah = slope * x_baru + intercept
        jarak = 1 / n + (x_baru - x.mean()) ** 2 / ragam_x
        ci = T_KRITIS[n - 2] * galat_baku * np.sqrt(jarak)
        pi = T_KRITIS[n - 2] * galat_baku * np.sqrt(1 + jarak)
        titik = np.clip([tengah, tengah - ci, tengah + ci, tengah - pi, tengah + pi], 0, 100)
        proyeksi.append(tuple(float(angka) for angka in titik))

    galat = np.array(galat_loocv(nilai))
    return Regresi(
        slope=float(slope),
        intercept=float(intercept),
        r2=1 - float(np.sum(sisa**2)) / ragam_y if ragam_y else 0.0,
        mae=float(np.mean(np.abs(galat))),
        rmse=float(np.sqrt(np.mean(galat**2))),
        galat_loocv=tuple(float(g) for g in galat),
        proyeksi=tuple(proyeksi),
    )
