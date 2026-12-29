"""Penulisan angka dan daftar menurut kebiasaan Indonesia."""

from collections.abc import Sequence
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

TANDA_MINUS = "−"
BULAN = ("Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des")
BILANGAN = (
    "nol",
    "satu",
    "dua",
    "tiga",
    "empat",
    "lima",
    "enam",
    "tujuh",
    "delapan",
    "sembilan",
    "sepuluh",
    "sebelas",
    "dua belas",
)


def format_angka(nilai: float) -> str:
    """3644 menjadi "3.644"."""
    return format_desimal(nilai, 0)


def format_desimal(nilai: float, desimal: int = 2) -> str:
    """42.78 menjadi "42,78" dengan jumlah desimal tetap."""
    bulat = Decimal(abs(nilai)).quantize(Decimal(1).scaleb(-desimal), ROUND_HALF_UP)
    teks = f"{bulat:,}".translate(str.maketrans(",.", ".,"))
    return f"{TANDA_MINUS}{teks}" if nilai < 0 else teks


def format_persen(nilai: float, desimal: int = 2) -> str:
    """42.78 menjadi "42,78%"."""
    return f"{format_desimal(nilai, desimal)}%"


def format_ringkas(nilai: float, maks_desimal: int = 2) -> str:
    """50 menjadi "50" dan 6.7 menjadi "6,7": desimal hanya ditulis bila perlu."""
    teks = format_desimal(nilai, maks_desimal)
    return teks.rstrip("0").rstrip(",") if "," in teks else teks


def format_persen_ringkas(nilai: float, maks_desimal: int = 2) -> str:
    """50 menjadi "50%" dan 6.7 menjadi "6,7%"."""
    return f"{format_ringkas(nilai, maks_desimal)}%"


def format_selisih(nilai: float, desimal: int = 2) -> str:
    """5.47 menjadi "+5,47" dan -0.88 menjadi "−0,88"."""
    return f"{'+' if nilai >= 0 else ''}{format_desimal(nilai, desimal)}"


def format_tanggal(tanggal: date) -> str:
    """Misalnya "8 Des 2026"."""
    return f"{tanggal.day} {BULAN[tanggal.month - 1]} {tanggal.year}"


def sebut_bilangan(nilai: int) -> str:
    """6 menjadi "enam". Di atas dua belas tetap ditulis dengan angka."""
    return BILANGAN[nilai] if 0 <= nilai < len(BILANGAN) else str(nilai)


def gabung_daftar(item: Sequence[str]) -> str:
    """["AR1", "AR4", "AR6"] menjadi "AR1, AR4, dan AR6"."""
    if len(item) <= 2:
        return " dan ".join(item)
    return f"{', '.join(item[:-1])}, dan {item[-1]}"
