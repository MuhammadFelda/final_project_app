"""Alamat semua halaman. Selalu pakai konstanta ini, jangan menulis alamat langsung di kode lain."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Rute:
    berkas: str
    alamat: str
    judul: str
    """Nama di tab browser."""
    jalur: str
    """Teks di bilah atas, setelah "Beranda /"."""


def _rute(berkas: str, alamat: str, judul: str, jalur: str | None = None) -> Rute:
    return Rute(f"src/final_project_app/halaman/{berkas}.py", alamat, judul, jalur or judul)


MASUK = _rute("masuk", "masuk", "Masuk")
BERANDA = _rute("beranda", "beranda", "Beranda")
KEGIATAN = _rute(
    "kegiatan",
    "kegiatan",
    "Kegiatan Penelitian & Pengabdian",
    "Kegiatan & luaran · Kegiatan Penelitian & Pengabdian",
)
PUBLIKASI_HKI = _rute(
    "publikasi_hki", "publikasi-hki", "Publikasi & HKI", "Kegiatan & luaran · Publikasi & HKI"
)
INDIKATOR = _rute("indikator", "indikator", "Indikator RIPI", "Capaian indikator · Indikator RIPI")
DETAIL = _rute(
    "detail_indikator", "detail", "Detail & proyeksi", "Capaian indikator · Detail & proyeksi"
)
PERBANDINGAN = _rute(
    "perbandingan", "perbandingan", "Perbandingan unit", "Capaian indikator · Perbandingan unit"
)
EKSPOR = _rute("ekspor", "ekspor", "Ekspor laporan", "Laporan & data · Ekspor laporan")
METODE = _rute("metode", "metode", "Metode & data", "Laporan & data · Metode & data")
KELOLA_DATA = _rute("kelola_data", "kelola-data", "Kelola data", "Laporan & data · Kelola data")
TINJAU_SK = _rute(
    "tinjau_sk", "tinjau-sk", "Tinjau hasil bacaan SK", "Kelola data · Dokumen SK · Tinjau"
)

SEMUA_RUTE = (
    MASUK,
    BERANDA,
    KEGIATAN,
    PUBLIKASI_HKI,
    INDIKATOR,
    DETAIL,
    PERBANDINGAN,
    EKSPOR,
    METODE,
    KELOLA_DATA,
    TINJAU_SK,
)
