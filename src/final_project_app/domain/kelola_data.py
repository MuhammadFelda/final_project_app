"""Bentuk data halaman Kelola data."""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from enum import StrEnum


@dataclass(frozen=True)
class RiwayatProses:
    waktu: str
    sumber: str
    unit: int
    model: int
    berhasil: bool


@dataclass(frozen=True)
class RiwayatProdi:
    prodi: str
    masa: str
    berlaku: bool


@dataclass(frozen=True)
class KeanggotaanRg:
    tahun: int
    nama: str
    peran: str


@dataclass(frozen=True)
class KategoriStatus:
    """Pilihan saringan status dosen. `warna` adalah nama warna pada komponen chip."""

    label: str
    jumlah: int
    warna: str


@dataclass(frozen=True)
class Dosen:
    nama: str
    jabatan: str
    prodi: str
    kategori: str
    """Sama dengan `KategoriStatus.label`."""
    label_status: str
    warna_status: str
    riwayat_prodi: tuple[RiwayatProdi, ...]
    research_group: tuple[KeanggotaanRg, ...]


@dataclass(frozen=True)
class DataDosen:
    total: int
    kategori: list[KategoriStatus]
    daftar: list[Dosen]


@dataclass(frozen=True)
class SusunanRg:
    nama: str
    ketua: str
    anggota: int
    perubahan: str


@dataclass(frozen=True)
class DataSusunanRg:
    daftar: list[SusunanRg]
    perlu_diperbaiki: list[tuple[str, str]]
    """Nama dosen dan keterangan masalahnya."""


class Penanda(StrEnum):
    KEMITRAAN = "Kemitraan"
    TEMATIK = "Tematik"
    INTERNASIONAL = "Internasional"


@dataclass(frozen=True)
class AturanPenanda:
    kode: str
    jenis: str
    unit_dihitung: str
    penanda: tuple[Penanda, ...]
    """Cukup salah satu penanda yang terpenuhi."""


@dataclass(frozen=True)
class Skema:
    nama: str
    jenis: str
    kegiatan: int


@dataclass(frozen=True)
class DataSkema:
    total: int
    aturan: list[AturanPenanda]
    daftar: list[Skema]


def indikator_dari_skema(
    skema: Skema, penanda: Iterable[Penanda], aturan: Sequence[AturanPenanda]
) -> list[str]:
    """Skema masuk indikator bila jenisnya sama dan salah satu penandanya dihitung indikator itu."""
    dimiliki = set(penanda)
    return [
        item.kode for item in aturan if item.jenis == skema.jenis and dimiliki & set(item.penanda)
    ]


class StatusDokumen(StrEnum):
    DIPROSES = "Diproses"
    PERLU_DITINJAU = "Perlu ditinjau"
    SELESAI = "Selesai"
    GAGAL = "Gagal"


@dataclass(frozen=True)
class DokumenSk:
    nama_file: str
    keterangan: str
    status: StatusDokumen
    tahun: int | None = None
    jenis: str | None = None
    skema: str | None = None
    hasil: str | None = None


@dataclass(frozen=True)
class BarisSk:
    """Satu kegiatan yang terbaca dari SK beserta hasil pencocokan nama ketuanya."""

    judul: str
    ketua: str
    dana: int
    dosen: str | None = None
    """Terisi bila nama ketua langsung cocok dengan satu dosen."""
    kandidat: tuple[str, ...] = ()
    """Terisi bila ada beberapa nama mirip yang harus dipilih staf."""


@dataclass(frozen=True)
class HasilBacaSk:
    nama_file: str
    nomor: str
    tanggal: str
    tahun: str
    jenis: str
    skema: str
    jumlah_baris: int
    jumlah_cocok: int
    baris: list[BarisSk]
