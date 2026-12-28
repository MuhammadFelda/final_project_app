"""Tab Penelitian & Pengabdian di halaman Metode."""

from dataclasses import dataclass

from markupsafe import Markup

from final_project_app.bagian.metode.langkah import daftar_langkah
from final_project_app.domain.indikator import cari_indikator
from final_project_app.komponen.html import tampil
from final_project_app.komponen.tabel import Kolom, tabel

LANGKAH = [
    (
        "Sumber",
        "Rekap kegiatan Penelitian & Pengabdian 2021–2026 (1.248 kegiatan) dari modul rekan tim; "
        "kegiatan baru ditambah staf P3M.",
    ),
    (
        "Penautan ketua",
        "Nama ketua dicocokkan ke data dosen. Unit kegiatan = homebase ketua pada tahun kegiatan.",
    ),
    (
        "Pemetaan skema",
        "Staf P3M menandai skema: kemitraan, luar negeri, tematik. Tanpa pemetaan: menunggu.",
    ),
    ("Hitungan", "Basis kegiatan: % kegiatan. Basis prodi: % prodi. Basis RG: butuh anggota RG."),
]


@dataclass(frozen=True)
class AturanIndikator:
    kode: str
    jenis: str
    kategori_skema: str
    basis: str


ATURAN = [
    AturanIndikator("AR1", "Penelitian", "Kemitraan", "kegiatan"),
    AturanIndikator("AR5", "Penelitian", "Internasional", "prodi ÷ total prodi"),
    AturanIndikator("AR6", "Penelitian", "Tematik", "prodi ÷ total prodi"),
    AturanIndikator("AR7", "Pengabdian", "Tematik", "prodi ÷ total prodi"),
    AturanIndikator("AR8", "Pengabdian", "Internasional", "prodi ÷ total prodi"),
    AturanIndikator("AR10", "Penelitian", "Kemitraan atau Tematik", "RG ÷ total RG"),
]
KOLOM = [
    Kolom("Kode", 70, lambda a: a.kode, kelas="tebal"),
    Kolom("Indikator", 490, lambda a: cari_indikator(a.kode).nama_lengkap),
    Kolom("Jenis", 120, lambda a: a.jenis),
    Kolom("Kategori skema", 180, lambda a: a.kategori_skema),
    Kolom("Basis", 130, lambda a: a.basis),
]


def tampilkan() -> None:
    target = ", ".join(f"{a.kode} {cari_indikator(a.kode).target}%" for a in ATURAN)
    tampil(daftar_langkah(LANGKAH, "kegiatan"))
    tampil(
        Markup(
            '<section class="kartu j10"><h2 class="t-15 tebal">Proyeksi tren</h2>'
            '<p class="t-13 redup">Proyeksi 2029 memakai tren linear tahunan 2021–2026, lalu '
            "dibandingkan dengan target RIPI (kolom Innovative Polytechnic): {}.</p></section>"
        ).format(target)
    )
    tampil(tabel(KOLOM, ATURAN, "padat"))
