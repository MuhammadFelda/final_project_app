"""Tab Data bersama di halaman Metode."""

from dataclasses import dataclass

from markupsafe import Markup

from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.util.format import format_angka

DATA_INDUK = [
    (
        "Dosen dan unit",
        "Institusi → departemen → prodi, dosen aktif per tahun. Dipakai modul publikasi & HKI dan "
        "modul Penelitian & Pengabdian.",
    ),
    (
        "Pemadanan nama",
        "Menautkan penulis publikasi, inventor HKI, dan ketua kegiatan ke data dosen (nama lengkap "
        "atau inisial + nama belakang). 95% publikasi, 95% HKI, 93% ketua kegiatan tertaut.",
    ),
    (
        "Privasi",
        "Hanya nama, prodi, dan jabatan fungsional yang ditampilkan. NIP, tanggal lahir, dan data "
        "pribadi lain tidak dimuat.",
    ),
]


@dataclass(frozen=True)
class LogPembersihan:
    data: str
    aturan: str
    sebelum: int
    sesudah: int


LOG_PEMBERSIHAN = [
    LogPembersihan("Publikasi", "Dedup judul dan lintas sumber per tahun", 8098, 3835),
    LogPembersihan("Publikasi", "Dedup lintas tahun dan penggabungan co-author", 3835, 3787),
    LogPembersihan("Publikasi", "Dedup pengenal resmi (ID)", 3787, 3787),
    LogPembersihan("Publikasi", "Saring paten/HKI dan entri bukan artikel", 3787, 3751),
    LogPembersihan("Publikasi", "Hapus data kembar hasil cek manual", 3751, 3644),
    LogPembersihan("HKI", "Gabung SINTA, Sentra HKI PENS, PDKI; dedup ketat", 2456, 1026),
    LogPembersihan("HKI", "Hapus data kembar hasil cek manual", 1026, 1012),
    LogPembersihan("Penelitian", "Dedup judul dan tahun (termasuk SK mandiri 2025)", 2182, 2159),
    LogPembersihan("Penelitian", "Hapus data kembar hasil cek manual", 2159, 2087),
    LogPembersihan("Penelitian", "Keluarkan kegiatan pengabdian", 2087, 2084),
]
KOLOM = [
    Kolom("Data", 110, lambda b: b.data),
    Kolom("Aturan", 610, lambda b: b.aturan),
    Kolom("Sebelum", 90, lambda b: format_angka(b.sebelum)),
    Kolom("Sesudah", 90, lambda b: format_angka(b.sesudah)),
    Kolom("Dibuang", 90, lambda b: format_angka(b.sebelum - b.sesudah)),
]

CONTOH_PENELITIAN = [
    ("Tahun", "Judul", "Skema"),
    ("2025", "Analisis Pengaruh Biochar terhadap…", "Penelitian Fundamental"),
    ("2025", "AI-Powered Buoy untuk Pemantauan Perairan…", "Penelitian Lokal"),
    ("2024", "…", "…"),
]


def tampilkan() -> None:
    tampil(
        Markup(
            '<section class="kartu j14"><h2 class="t-15 tebal">Satu data induk untuk dua modul</h2>'
            "{}</section>"
        ).format(
            gabung(
                Markup(
                    '<div class="data-induk t-13"><h3 class="tebal">{}</h3><p class="redup">{}</p>'
                    "</div>"
                ).format(judul, isi)
                for judul, isi in DATA_INDUK
            )
        )
    )
    with expander("Log pembersihan data", "duplikat dibuang per aturan", "log"):
        tampil(tabel(KOLOM, LOG_PEMBERSIHAN, "padat", sudut="bawah"))
    with expander(
        "Data penelitian P3M (penyebut indikator AR4)",
        "2.084 judul · 2020–2025",
        "penelitian",
        ringkas=True,
    ):
        tampil(_contoh_penelitian())


def _contoh_penelitian() -> Markup:
    baris = gabung(
        Markup(
            '<p class="rincian penelitian redup"><span>{}</span><b>{}</b><span>{}</span></p>'
        ).format(*isi)
        for isi in CONTOH_PENELITIAN
    )
    return Markup(
        '<div class="kotak-rincian"><p class="t-12 redup">2.084 judul penelitian 2020–2025 dari '
        "P3M, dipakai hanya sebagai penyebut rasio (paten + hak cipta)/penelitian (AR4). Daftar "
        "kegiatan untuk ditelusuri ada di halaman Kegiatan Penelitian &amp; Pengabdian.</p>{}</div>"
    ).format(baris)
