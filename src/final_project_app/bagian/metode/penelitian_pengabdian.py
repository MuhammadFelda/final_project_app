"""Tab Penelitian & Pengabdian di halaman Metode, disetarakan dengan tab Publikasi & HKI."""

from markupsafe import Markup

from final_project_app.bagian.metode.langkah import daftar_langkah
from final_project_app.data.kegiatan import ambil_deret, ambil_kegiatan
from final_project_app.domain.indikator import Sumber, cari_indikator, indikator_dari_sumber
from final_project_app.domain.kegiatan import DataKegiatan
from final_project_app.domain.periode import Periode
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.util.format import format_angka, format_selisih

METODE_PROYEKSI = "Tren linear tahunan"
"""Nama metode yang tampil di halaman Detail & proyeksi."""

KOLOM_DEFINISI = [
    Kolom("Kode", 90, lambda d: d[0]),
    Kolom("Indikator", 300, lambda d: cari_indikator(d[0]).nama),
    Kolom("Rumus", 558, lambda d: d[1]),
    Kolom("Target", 90, lambda d: f"{cari_indikator(d[0]).target}%", rata="kanan"),
]

KOLOM_KECOCOKAN = [
    Kolom("Kode", 120, lambda k: k[0]),
    Kolom("Kemiringan per tahun", 510, lambda k: format_selisih(k[1])),
    Kolom("Tahun historis", 180, lambda k: k[2]),
    Kolom("Proyeksi 2029", 180, lambda k: k[3]),
]

DEFINISI = [
    ("AR1", "penelitian berkategori kemitraan ÷ total penelitian (basis kegiatan)"),
    ("AR5", "prodi dengan penelitian internasional ÷ total prodi (basis prodi)"),
    ("AR6", "prodi dengan penelitian tematik ÷ total prodi (basis prodi)"),
    ("AR7", "prodi dengan pengabdian tematik ÷ total prodi (basis prodi)"),
    ("AR8", "prodi dengan pengabdian internasional ÷ total prodi (basis prodi)"),
    ("AR10", "research group dengan penelitian kemitraan/tematik ÷ total RG (basis RG)"),
]


def tampilkan() -> None:
    kegiatan = ambil_kegiatan()
    periode = kegiatan.periode
    tampil(daftar_langkah(_langkah(periode, kegiatan), "kegiatan"))
    tampil(
        Markup('<div class="rumus-dan-batasan">{}{}</div>').format(
            _rumus(periode), _cakupan(_daftar_cakupan(periode, kegiatan))
        )
    )
    with expander(
        "Definisi 6 indikator RIPI · Penelitian & Pengabdian",
        "rumus dan target",
        "definisi-kegiatan",
        terbuka=True,
    ):
        tampil(tabel(KOLOM_DEFINISI, DEFINISI, sudut="bawah"))
    with expander(
        "Ringkasan model per indikator (PENS)",
        "kemiringan dan proyeksi 2029",
        "kecocokan-kegiatan",
    ):
        tampil(
            tabel(
                KOLOM_KECOCOKAN,
                _ringkasan_model(),
                "padat",
                sudut="bawah",
                pesan_kosong="Model Penelitian & Pengabdian belum dimuat.",
            )
        )


def _langkah(periode: Periode, kegiatan: DataKegiatan) -> list[tuple[str, str]]:
    jumlah = f" ({format_angka(kegiatan.total)} kegiatan)" if kegiatan.total else ""
    return [
        (
            "Kumpulkan",
            f"Data kegiatan penelitian & pengabdian (manual, impor, dokumen SK), "
            f"{periode.historis}{jumlah}.",
        ),
        (
            "Bersihkan",
            "Tautkan ketua ke data dosen, riwayat prodi, research group per tahun SK, dan penanda "
            "skema (Kemitraan, Tematik, Internasional).",
        ),
        (
            "Hitung indikator",
            "Nilai 6 indikator RIPI Penelitian & Pengabdian (AR1, AR5–AR8, AR10) pada basis "
            "kegiatan, prodi, dan research group.",
        ),
        ("Modelkan", f"Regresi tren linear per indikator dan unit; X = tahun − {periode.awal}."),
        (
            "Proyeksikan",
            f"Nilai {periode.proyeksi} diarsipkan pada tabel proyeksi dan dibandingkan dengan "
            "target RIPI.",
        ),
    ]


def _daftar_cakupan(periode: Periode, kegiatan: DataKegiatan) -> list[str]:
    ringkas_total = (
        f"{format_angka(kegiatan.penelitian)} penelitian dan "
        f"{format_angka(kegiatan.pengabdian)} pengabdian pada periode {periode.historis}."
        if kegiatan.total
        else f"Cakupan periode historis {periode.historis} dengan proyeksi {periode.proyeksi}."
    )
    return [
        ringkas_total,
        "Program studi dan research group kegiatan diturunkan dari ketua kegiatan pada tahun "
        "pelaksanaan.",
        "Setiap skema ditandai pada kategori Kemitraan, Tematik, dan/atau Internasional untuk "
        "pemetaan otomatis ke 6 indikator RIPI.",
        "Kegiatan dapat berasal dari input manual, impor data, maupun ekstraksi dokumen SK "
        "yang telah ditinjau staf P3M.",
        "Gunakan proyeksi sebagai panduan perencanaan dan pemantauan capaian indikator unit "
        "menuju target 2029.",
    ]


def _rumus(periode: Periode) -> Markup:
    rumus = [
        ("Model", f"ŷ = a + b · (tahun − {periode.awal})"),
        ("Ketercapaian", "proyeksi ÷ target × 100%"),
        ("Status", "TERCAPAI bila ketercapaian ≥ 100%"),
        ("Basis hitung", "Kegiatan (AR1), Prodi (AR5–AR8), Research Group (AR10)"),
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


def _cakupan(daftar: list[str]) -> Markup:
    return Markup(
        '<section class="kartu kartu-bayangan kartu-lembut j16"><h2 class="t-h3">'
        'Data dan cakupan</h2><ul class="batasan tumpuk j16">{}</ul></section>'
    ).format(gabung(Markup('<li class="t-body">{}</li>').format(isi) for isi in daftar))


def _ringkasan_model() -> list[tuple[str, float, str, str]]:
    deret = ambil_deret()
    baris = []
    for indikator in indikator_dari_sumber(Sumber.PENELITIAN_PENGABDIAN):
        item = deret.get(indikator.kode)
        if not item or not item.historis or not item.proyeksi:
            continue
        awal, akhir = item.historis[0].tahun, item.historis[-1].tahun
        proyeksi = f"{item.proyeksi[-1].nilai:.1f}%".replace(".", ",")
        baris.append((indikator.kode, item.kemiringan, f"{awal}–{akhir}", proyeksi))
    return baris
