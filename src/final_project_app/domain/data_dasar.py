from dataclasses import dataclass


@dataclass(frozen=True)
class DataDasar:
    """Jumlah data di balik angka satu unit. `None` berarti belum tersedia."""

    jumlah_prodi: int
    research_group: int
    dosen_aktif: int
    """Pada tahun data terakhir."""
    dosen_tercatat: int | None = None
    publikasi: int | None = None
    hki: int | None = None
    penelitian: int | None = None
