"""Tab Data bersama di halaman Metode."""

from markupsafe import Markup

from final_project_app.data.kegiatan import ambil_kegiatan
from final_project_app.domain.asal import RingkasanLuaran
from final_project_app.domain.unit import INSTITUSI
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.publikasi_hki.data import (
    ambil_data_dasar,
    ambil_log_pembersihan,
    ambil_periode,
    ambil_ringkasan_luaran,
)
from final_project_app.util.format import format_angka, format_persen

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
                for judul, isi in _data_induk(ambil_ringkasan_luaran())
            )
        )
    )
    with expander("Log pembersihan data", "duplikat dibuang per aturan", "log"):
        tampil(tabel(KOLOM, ambil_log_pembersihan(), "padat", sudut="bawah"))
    jumlah = format_angka(ambil_data_dasar(INSTITUSI).penelitian)
    tahun = ambil_periode().historis
    with expander(
        "Data penelitian P3M (penyebut indikator AR4)",
        f"{jumlah} judul · {tahun}",
        "penelitian",
        ringkas=True,
    ):
        tampil(_contoh_penelitian(jumlah, tahun))


def _data_induk(luaran: RingkasanLuaran) -> list[tuple[str, str]]:
    return [
        (
            "Dosen dan unit",
            "Institusi → departemen → prodi, dosen aktif per tahun. Dipakai modul publikasi & HKI "
            "dan modul Penelitian & Pengabdian.",
        ),
        (
            "Pemadanan nama",
            "Menautkan penulis publikasi, inventor HKI, dan ketua kegiatan ke data dosen (nama "
            "lengkap atau inisial + nama belakang). "
            f"{format_persen(luaran.persen_publikasi_tertaut, 0)} publikasi, "
            f"{format_persen(luaran.persen_hki_tertaut, 0)} HKI, "
            f"{format_persen(ambil_kegiatan().persen_tertaut, 0)} ketua kegiatan tertaut.",
        ),
        (
            "Privasi",
            "Hanya nama, prodi, dan jabatan fungsional yang ditampilkan. NIP, tanggal lahir, dan "
            "data pribadi lain tidak dimuat.",
        ),
    ]


def _contoh_penelitian(jumlah: str, tahun: str) -> Markup:
    baris = gabung(
        Markup('<p class="rincian redup"><span>{}</span><b>{}</b><span>{}</span></p>').format(*isi)
        for isi in CONTOH_PENELITIAN
    )
    return Markup(
        '<div class="kotak-rincian"><p class="t-12 redup">{} judul penelitian {} dari '
        "P3M, dipakai hanya sebagai penyebut rasio (paten + hak cipta)/penelitian (AR4). Daftar "
        "kegiatan untuk ditelusuri ada di halaman Kegiatan Penelitian &amp; Pengabdian.</p>{}</div>"
    ).format(jumlah, tahun, baris)
