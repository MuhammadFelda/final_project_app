"""Data contoh halaman Kelola data. Nama file dan nomor SK dibuat untuk prototipe."""

from final_project_app.domain.kelola_data import (
    AturanPenanda,
    BarisSk,
    DataDosen,
    DataSkema,
    DataSusunanRg,
    DokumenSk,
    Dosen,
    HasilBacaSk,
    KategoriStatus,
    KeanggotaanRg,
    Penanda,
    RiwayatProdi,
    RiwayatProses,
    Skema,
    StatusDokumen,
    SusunanRg,
)

PENELITIAN = "Penelitian"
PKM = "Pengabdian kepada Masyarakat"

RIWAYAT_PROSES = [
    RiwayatProses("13 Des 2026 · 14.05", "data/seed + data/records", 35, 245, True),
    RiwayatProses("8 Des 2026 · 09.30", "Unggahan admin P3M", 35, 245, True),
]


def _dosen(
    nama: str,
    jabatan: str,
    prodi: str,
    kategori: str = "Aktif",
    label_status: str = "Aktif",
    warna_status: str = "sukses",
    riwayat_prodi: tuple[RiwayatProdi, ...] = (),
    research_group: tuple[KeanggotaanRg, ...] = (),
) -> Dosen:
    return Dosen(
        nama,
        jabatan,
        prodi,
        kategori,
        label_status,
        warna_status,
        riwayat_prodi or (RiwayatProdi(prodi, "Sekarang", berlaku=True),),
        research_group,
    )


DOSEN = DataDosen(
    total=271,
    kategori=[
        KategoriStatus("Aktif", 214, "sukses"),
        KategoriStatus("Tugas belajar dalam negeri", 18, "peringatan"),
        KategoriStatus("Tugas belajar luar negeri", 15, "peringatan"),
        KategoriStatus("Penugasan luar", 6, "info"),
        KategoriStatus("Pensiun", 12, "netral"),
        KategoriStatus("Tidak aktif", 6, "netral"),
    ],
    daftar=[
        _dosen(
            "Amang Sudarsono",
            "Guru Besar",
            "S3 Sistem Siber Fisik",
            riwayat_prodi=(
                RiwayatProdi(
                    "S3 Sistem Siber Fisik", "1 Sep 2023 – sekarang · SK nomor dari P3M", True
                ),
                RiwayatProdi(
                    "STr Teknik Elektronika", "s.d. 31 Agu 2023 · ditutup saat pindah prodi", False
                ),
            ),
            research_group=(
                KeanggotaanRg(2025, "RG Sistem Siber Fisik", "Ketua"),
                KeanggotaanRg(2024, "RG Sistem Siber Fisik", "Anggota"),
            ),
        ),
        _dosen("M. Udin Harun Al Rasyid", "Guru Besar", "S3 Sistem Siber Fisik"),
        _dosen(
            "Andhik Ampuh Yunanto",
            "Lektor",
            "STr Teknik Informatika",
            "Tugas belajar luar negeri",
            "Tugas belajar LN",
            "peringatan",
        ),
        _dosen("Eko Budi Utomo", "Lektor", "STr Teknik Mekatronika"),
        _dosen("I Gede Puja Astawa", "Guru Besar", "S2 Teknik Elektronika"),
        _dosen(
            "Nu Rhahida Arini",
            "Lektor Kepala",
            "STr Sistem Pembangkit Energi",
            "Penugasan luar",
            "Penugasan luar",
            "info",
        ),
        _dosen("Riyanto Sigit", "Guru Besar", "STr Teknik Komputer"),
    ],
)

SUSUNAN_RG = DataSusunanRg(
    daftar=[
        SusunanRg(
            "Knowledge Engineering (Knowing)",
            "Aliridho Barakbah",
            12,
            "Ketua berganti (2024: Tita Karlita)",
        ),
        SusunanRg(
            "Data Centric Artificial Intelligent and e-Business System",
            "Arna Fariza",
            12,
            "Tetap",
        ),
        SusunanRg(
            "Mobile Communication and Security", "Amang Sudarsono", 6, "Tetap · 1 anggota ganda"
        ),
        SusunanRg(
            "Industrial Robotic and IoT (IRIT)",
            "Fernando Ardilla",
            4,
            "Ketua berganti · 1 anggota ganda",
        ),
        SusunanRg(
            "Serious Game (SEGA)",
            "Fardani Annisa Damastuti",
            3,
            "Ketua berganti · anggota 5 → 3",
        ),
        SusunanRg(
            "Energy Conversion Engineering",
            "Arrad Ghani Safitra",
            2,
            "Nama baru (2024: Thermal Engineering)",
        ),
    ],
    perlu_diperbaiki=[
        (
            "Reni Soelistijorini",
            "Tercatat di: Mobile Communication and Security dan Industrial Robotic and IoT (IRIT), "
            "di SK 2023, 2024, dan 2025",
        ),
    ],
)

SKEMA = DataSkema(
    total=56,
    aturan=[
        AturanPenanda("AR1", PENELITIAN, "Penelitian prodi", (Penanda.KEMITRAAN,)),
        AturanPenanda("AR5", PENELITIAN, "Program studi", (Penanda.INTERNASIONAL,)),
        AturanPenanda("AR6", PENELITIAN, "Program studi", (Penanda.TEMATIK,)),
        AturanPenanda("AR7", PKM, "Program studi", (Penanda.TEMATIK,)),
        AturanPenanda("AR8", PKM, "Program studi", (Penanda.INTERNASIONAL,)),
        AturanPenanda("AR10", PENELITIAN, "Research group", (Penanda.KEMITRAAN, Penanda.TEMATIK)),
    ],
    daftar=[
        Skema("Pengabdian kepada Masyarakat Mandiri", PKM, 208),
        Skema("Penelitian Lokal - Skema Terapan", PENELITIAN, 176),
        Skema("Pengabdian kepada Masyarakat Penugasan", PKM, 176),
        Skema("Program Studi", PENELITIAN, 138),
        Skema("Penelitian Lokal - Skema Dasar", PENELITIAN, 101),
    ],
)

DOKUMEN_SK = [
    DokumenSk(
        "SK_Penelitian_Terapan_2026.pdf",
        "No. 0412/PL14/HK.01/2026 · 2 Mar 2026",
        StatusDokumen.PERLU_DITINJAU,
        2026,
        PENELITIAN,
        "Penelitian Lokal - Skema Terapan",
        "18 baris terbaca",
    ),
    DokumenSk("SK_PkM_Mandiri_2026.pdf", "Sedang dibaca…", StatusDokumen.DIPROSES, 2026),
    DokumenSk(
        "SK_PkM_Penugasan_2025.pdf",
        "No. 1187/PL14/HK.01/2025 · 14 Jul 2025",
        StatusDokumen.SELESAI,
        2025,
        PKM,
        "Pengabdian kepada Masyarakat Penugasan",
        "22 kegiatan dibuat",
    ),
    DokumenSk(
        "pindaian_SK_2024.pdf",
        "Teks tidak terbaca: file berupa gambar pindaian. Unggah PDF asli atau isi kegiatan "
        "manual.",
        StatusDokumen.GAGAL,
    ),
]

HASIL_BACA_SK = HasilBacaSk(
    nama_file="SK_Penelitian_Terapan_2026.pdf",
    nomor="0412/PL14/HK.01/2026",
    tanggal="2 Maret 2026",
    tahun="2026",
    jenis=PENELITIAN,
    skema="Penelitian Lokal - Skema Terapan",
    jumlah_baris=18,
    jumlah_cocok=15,
    baris=[
        BarisSk(
            "Sistem pemantauan kualitas air berbasis IoT untuk tambak (contoh)",
            "Dr. Ir. Amang Sudarsono, M.T.",
            45_000_000,
            dosen="Amang Sudarsono",
        ),
        BarisSk(
            "Deteksi dini kerusakan motor listrik dengan analisis getaran (contoh)",
            "Eko B. Utomo",
            30_000_000,
            kandidat=("Eko Budi Utomo", "Eko Budi Santoso"),
        ),
        BarisSk(
            "Model prediksi beban jaringan seluler kampus (contoh)",
            "I G. Puja Astawa",
            35_000_000,
            kandidat=("I Gede Puja Astawa", "I Gede Astawa"),
        ),
        BarisSk(
            "Aplikasi pembelajaran bahasa isyarat (contoh)",
            "Budi Santoso (dosen tamu)",
            20_000_000,
        ),
    ],
)
