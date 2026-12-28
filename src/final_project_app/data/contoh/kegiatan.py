"""Data contoh halaman Kegiatan Penelitian & Pengabdian."""

from final_project_app.domain.kegiatan import PENELITIAN, PENGABDIAN, DataKegiatan, Kegiatan
from final_project_app.domain.kpi import Kpi

KEGIATAN = DataKegiatan(
    total=1248,
    jumlah_skema=56,
    ketua_belum_tertaut=84,
    kpi=[
        Kpi("kalender", "Total kegiatan", "1.248", "2021–2026"),
        Kpi("cari", "Penelitian", "689", "55,2% dari kegiatan"),
        Kpi("modul", "Pengabdian kepada Masyarakat", "559", "44,8% dari kegiatan"),
        Kpi("dosen", "Dosen sebagai ketua", "200", "93% nama ketua tertaut"),
    ],
    per_tahun=[
        (2021, 77, 17),
        (2022, 102, 163),
        (2023, 96, 134),
        (2024, 173, 73),
        (2025, 134, 105),
        (2026, 107, 67),
    ],
    skema_terbanyak=[
        ("Pengabdian kepada Masyarakat Mandiri", 208),
        ("Penelitian Lokal - Skema Terapan", 176),
        ("Pengabdian kepada Masyarakat Penugasan", 176),
        ("Program Studi", 138),
        ("Penelitian Lokal - Skema Dasar", 101),
        ("Penelitian Mandiri", 86),
    ],
    daftar=[
        Kegiatan(
            2025,
            "A Study of Acoustic Parameters of Transformer Oil…",
            PENELITIAN,
            "Penelitian Mandiri",
            "Agus Indra Gunawan",
            "S2 Teknik Elektronika",
        ),
        Kegiatan(
            2025,
            "AI-Powered Buoy untuk Pemantauan Perairan…",
            PENELITIAN,
            "Penelitian Lokal - Skema Dasar",
            "Faridatun Nadziroh",
            "STr Teknik Telekomunikasi",
        ),
        Kegiatan(
            2025,
            "Alat Pemandu Operator Mesin Crimping Kabel…",
            PENELITIAN,
            "Penelitian Mandiri",
            "Iwan Kurnianto Wibowo",
            "STr Teknik Komputer",
        ),
        Kegiatan(
            2025,
            "Analisis Kinerja Golang pada Layanan Mikro…",
            PENELITIAN,
            "Penelitian Mandiri",
            "Yanuar Risah Prayogi",
            "STr Teknik Informatika",
        ),
        Kegiatan(
            2025,
            "Analisis Pengaruh Biochar terhadap…",
            PENELITIAN,
            "Penelitian Fundamental - Reguler",
            "Arrad Ghani Safitra",
            "STr Sistem Pembangkit Energi",
        ),
        Kegiatan(
            2025,
            "Analisis dan Klasifikasi Curah Hujan di Kelurahan Keputih",
            PENGABDIAN,
            "Program Studi",
            "Nailul Muna",
            "STr Teknik Telekomunikasi",
        ),
        Kegiatan(
            2025,
            "Aplikasi Pemasaran dan Penjualan Ikan Berbasis Android…",
            PENGABDIAN,
            "Program Studi",
            "Mohammad Robihul Mufid",
            "D3PSDKU-LA Teknik Informatika",
        ),
        Kegiatan(
            2025,
            "Bedah Buku Aplikasi Internet of Things dengan Arduino…",
            PENGABDIAN,
            "Pengabdian kepada Masyarakat Mandiri",
            "Ira Prasetyaningrum",
            "D3PJJ Teknik Informatika",
        ),
    ],
)
