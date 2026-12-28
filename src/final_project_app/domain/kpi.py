from dataclasses import dataclass


@dataclass(frozen=True)
class Kpi:
    """Satu kartu angka di bagian atas halaman."""

    ikon: str
    label: str
    nilai: str
    catatan: str
