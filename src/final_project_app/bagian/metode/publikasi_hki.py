"""Tab Publikasi & HKI di halaman Metode."""

from markupsafe import Markup

from final_project_app.bagian.metode.langkah import daftar_langkah
from final_project_app.domain.asal import RingkasanLuaran
from final_project_app.domain.data_dasar import DataDasar
from final_project_app.domain.indikator import cari_indikator
from final_project_app.domain.periode import Periode
from final_project_app.domain.unit import INSTITUSI
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.publikasi_hki.data import (
    ambil_data_dasar,
    ambil_kecocokan_model,
    ambil_periode,
    ambil_ringkasan_luaran,
)
from final_project_app.util.format import format_angka, format_desimal, format_selisih

KOLOM_DEFINISI = [
    Kolom("Kode", 90, lambda d: d[0]),
    Kolom("Indikator", 300, lambda d: cari_indikator(d[0]).nama),
    Kolom("Rumus", 558, lambda d: d[1]),
    Kolom("Target", 90, lambda d: f"{cari_indikator(d[0]).target}%", rata="kanan"),
]


KOLOM_KECOCOKAN = [
    Kolom("Kode", 120, lambda k: k.kode),
    Kolom("Kemiringan per tahun", 510, lambda k: format_selisih(k.kemiringan)),
    Kolom("R²", 120, lambda k: format_desimal(k.r2)),
    Kolom("MAE", 120, lambda k: format_desimal(k.mae)),
    Kolom("RMSE", 120, lambda k: format_desimal(k.rmse)),
]


def tampilkan() -> None:
    periode = ambil_periode()
    data = ambil_data_dasar(INSTITUSI)
    batasan = _daftar_batasan(periode, data, ambil_ringkasan_luaran())
    tampil(daftar_langkah(_langkah(periode), "publikasi"))
    tampil(
        Markup('<div class="rumus-dan-batasan">{}{}</div>').format(
            _rumus(periode), _batasan(batasan)
        )
    )
    with expander(
        "Definisi 6 indikator RIPI · Publikasi & HKI", "rumus dan target", "definisi", terbuka=True
    ):
        tampil(tabel(KOLOM_DEFINISI, _definisi(data.research_group), sudut="bawah"))
    with expander(
        "Kecocokan model per indikator (PENS)", "kemiringan, R², galat LOOCV", "kecocokan"
    ):
        tampil(tabel(KOLOM_KECOCOKAN, ambil_kecocokan_model(), "padat", sudut="bawah"))


def _langkah(periode: Periode) -> list[tuple[str, str]]:
    return [
        (
            "Kumpulkan",
            f"Data SINTA (publikasi) dan P3M (HKI, penelitian), {periode.historis}.",
        ),
        ("Bersihkan", "Hapus duplikat, satukan nama dosen, tetapkan homebase per tahun."),
        (
            "Hitung indikator",
            "Nilai 6 indikator RIPI Publikasi & HKI per institusi, departemen, dan prodi.",
        ),
        ("Modelkan", f"Regresi linear OLS per indikator dan unit; X = tahun − {periode.awal}."),
        ("Proyeksikan", f"Nilai {periode.proyeksi} dengan CI/PI 95%, dibatasi 0–100%."),
    ]


def _daftar_batasan(periode: Periode, data: DataDasar, luaran: RingkasanLuaran) -> list[str]:
    return [
        f"{format_angka(data.publikasi)} publikasi, {format_angka(data.hki)} HKI "
        f"({format_angka(luaran.paten)} paten, {format_angka(luaran.hak_cipta)} hak cipta), "
        f"{format_angka(data.penelitian)} penelitian, "
        f"{luaran.dosen_paling_sedikit}–{luaran.dosen_paling_banyak} dosen aktif per tahun.",
        f"Perhitungan menggunakan {len(periode.tahun)} titik data historis per indikator "
        f"({periode.historis}) dengan rentang keyakinan 95% sesuai ukuran masing-masing unit.",
        "AR9 (research group) dihitung di tingkat institusi saja.",
        "Tautan luaran ke dosen memakai pemadanan nama.",
        "Gunakan proyeksi sebagai panduan perencanaan dan pemantauan capaian indikator unit "
        "menuju target 2029.",
    ]


def _definisi(jumlah_rg: int) -> list[tuple[str, str]]:
    return [
        ("LBE4", "dosen dengan ≥1 jurnal Q1–Q4 ÷ dosen aktif"),
        ("LBE5", "dosen dengan ≥1 paten ÷ dosen aktif"),
        ("AR2", "jurnal Q1–Q4 ÷ total publikasi"),
        ("AR3", "seminar internasional bereputasi ÷ total publikasi"),
        ("AR4", "(paten + hak cipta) ÷ penelitian"),
        ("AR9", f"research group dengan publikasi bereputasi ÷ {jumlah_rg} RG"),
    ]


def _rumus(periode: Periode) -> Markup:
    rumus = [
        ("Model", f"ŷ = a + b · (tahun − {periode.awal})"),
        ("Ketercapaian", "proyeksi ÷ target × 100%"),
        ("Status", "TERCAPAI bila ketercapaian ≥ 100%"),
        ("Validasi", "Leave-one-out (LOOCV): MAE dan RMSE"),
    ]
    isi = gabung(
        Markup(
            '<div class="rumus"><span class="t-label redup">{}</span>'
            '<span class="t-body semi biru">{}</span></div>'
        ).format(label, isi_rumus)
        for label, isi_rumus in rumus
    )
    return Markup(
        '<section class="kartu kartu-bayangan kartu-lembut j16"><h2 class="t-h3">'
        "Rumus yang dipakai</h2>{}</section>"
    ).format(isi)


def _batasan(daftar: list[str]) -> Markup:
    return Markup(
        '<section class="kartu kartu-bayangan kartu-lembut j16"><h2 class="t-h3">'
        'Data dan cakupan</h2><ul class="batasan tumpuk j16">{}</ul></section>'
    ).format(gabung(Markup('<li class="t-body">{}</li>').format(isi) for isi in daftar))
