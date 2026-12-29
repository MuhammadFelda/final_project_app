"""Rentang tahun data."""

from dataclasses import dataclass

from final_project_app.domain.indikator import TAHUN_TARGET


@dataclass(frozen=True)
class Periode:
    awal: int
    akhir: int

    @property
    def tahun(self) -> range:
        return range(self.awal, self.akhir + 1)

    @property
    def historis(self) -> str:
        """Misalnya "2020–2025"."""
        return tulis_rentang(self.awal, self.akhir)

    @property
    def proyeksi(self) -> str:
        """Misalnya "2026–2029"."""
        return tulis_rentang(self.akhir + 1, TAHUN_TARGET)


def tulis_rentang(awal: int, akhir: int) -> str:
    return str(akhir) if awal == akhir else f"{awal}–{akhir}"
