"""Tab Publikasi & HKI di halaman Metode."""

from dataclasses import dataclass

from markupsafe import Markup

from final_project_app.bagian.metode.langkah import daftar_langkah
from final_project_app.domain.indikator import cari_indikator
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.util.format import format_desimal, format_selisih

LANGKAH = [
    ("Kumpulkan", "Data SINTA (publikasi) dan P3M (HKI, penelitian), 2020–2025."),
    ("Bersihkan", "Hapus duplikat, satukan nama dosen, tetapkan homebase per tahun."),
    (
        "Hitung indikator",
        "Nilai 6 indikator RIPI Publikasi & HKI per institusi, departemen, dan prodi.",
    ),
    ("Modelkan", "Regresi linear OLS per indikator dan unit; X = tahun − 2020."),
    ("Proyeksikan", "Nilai 2026–2029 dengan CI/PI 95%, dibatasi 0–100%."),
]
RUMUS = [
    ("Model", "ŷ = a + b · (tahun − 2020)"),
    ("Ketercapaian", "proyeksi ÷ target × 100%"),
    ("Status", "TERCAPAI bila ketercapaian ≥ 100%"),
    ("Validasi", "Leave-one-out (LOOCV): MAE dan RMSE"),
]
BATASAN = [
    "3.644 publikasi, 1.012 HKI (167 paten, 815 hak cipta), 2.084 penelitian, 198–239 dosen aktif "
    "per tahun.",
    "Hanya 6 titik data per indikator (2020–2025), jadi rentang keyakinan lebar, terutama untuk "
    "prodi kecil.",
    "AR9 (research group) dihitung di tingkat institusi saja.",
    "Tautan luaran ke dosen memakai pemadanan nama; nama yang ambigu tidak ditautkan.",
    "Proyeksi adalah tren, bukan kepastian: gunakan untuk peringatan dini, bukan penilaian "
    "individu.",
]
DEFINISI = [
    ("LBE4", "dosen dengan ≥1 jurnal Q1–Q4 ÷ dosen aktif"),
    ("LBE5", "dosen dengan ≥1 paten ÷ dosen aktif"),
    ("AR2", "jurnal Q1–Q4 ÷ total publikasi"),
    ("AR3", "seminar internasional bereputasi ÷ total publikasi"),
    ("AR4", "(paten + hak cipta) ÷ penelitian"),
    ("AR9", "research group dengan publikasi bereputasi ÷ 45 RG"),
]
KOLOM_DEFINISI = [
    Kolom("Kode", 90, lambda d: d[0]),
    Kolom("Indikator", 300, lambda d: cari_indikator(d[0]).nama),
    Kolom("Rumus", 558, lambda d: d[1]),
    Kolom("Target", 90, lambda d: f"{cari_indikator(d[0]).target}%", rata="kanan"),
]


@dataclass(frozen=True)
class KecocokanModel:
    kode: str
    kemiringan: float
    r2: float
    mae: float
    rmse: float


KECOCOKAN = [
    KecocokanModel("LBE4", 2.91, 0.69, 4.22, 4.81),
    KecocokanModel("LBE5", 3.02, 0.38, 9.2, 10.84),
    KecocokanModel("AR2", 2.5, 0.9, 2.13, 2.47),
    KecocokanModel("AR3", -0.06, 0, 5.91, 7.01),
    KecocokanModel("AR4", 12.83, 0.83, 14.01, 14.41),
    KecocokanModel("AR9", 1.9, 0.28, 5.86, 8.82),
]
KOLOM_KECOCOKAN = [
    Kolom("Kode", 120, lambda k: k.kode),
    Kolom("Kemiringan per tahun", 510, lambda k: format_selisih(k.kemiringan)),
    Kolom("R²", 120, lambda k: format_desimal(k.r2)),
    Kolom("MAE", 120, lambda k: format_desimal(k.mae)),
    Kolom("RMSE", 120, lambda k: format_desimal(k.rmse)),
]


def tampilkan() -> None:
    tampil(daftar_langkah(LANGKAH, "publikasi"))
    tampil(Markup('<div class="rumus-dan-batasan">{}{}</div>').format(_rumus(), _batasan()))
    with expander(
        "Definisi 6 indikator RIPI · Publikasi & HKI", "rumus dan target", "definisi", terbuka=True
    ):
        tampil(tabel(KOLOM_DEFINISI, DEFINISI, sudut="bawah"))
    with expander(
        "Kecocokan model per indikator (PENS)", "kemiringan, R², galat LOOCV", "kecocokan"
    ):
        tampil(tabel(KOLOM_KECOCOKAN, KECOCOKAN, "padat", sudut="bawah"))


def _rumus() -> Markup:
    isi = gabung(
        Markup(
            '<div class="rumus"><span class="t-label redup">{}</span>'
            '<span class="t-body semi biru">{}</span></div>'
        ).format(label, rumus)
        for label, rumus in RUMUS
    )
    return Markup(
        '<section class="kartu kartu-bayangan kartu-lembut j16"><h2 class="t-h3">'
        "Rumus yang dipakai</h2>{}</section>"
    ).format(isi)


def _batasan() -> Markup:
    return Markup(
        '<section class="kartu kartu-bayangan kartu-lembut j16"><h2 class="t-h3">'
        'Data dan batasan</h2><ul class="batasan tumpuk j16">{}</ul></section>'
    ).format(gabung(Markup('<li class="t-body">{}</li>').format(isi) for isi in BATASAN))
