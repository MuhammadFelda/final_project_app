"""Kalimat khusus dari Figma untuk sebagian indikator di tingkat institusi."""

from final_project_app.domain.capaian import Narasi

NARASI = {
    "LBE4": Narasi(
        "Jika tren 2020–2025 berlanjut, sekitar 43 dari 100 dosen akan punya publikasi di jurnal "
        "Q1–Q4 pada 2029. Agar target tercapai, kenaikannya perlu sekitar 5,2 poin per tahun, "
        "sedangkan tren saat ini 2,9 poin per tahun.",
        "Persentase dosen berpublikasi jurnal Q1–Q4",
    ),
    "AR4": Narasi(
        "Paten dan hak cipta tumbuh lebih cepat daripada jumlah penelitian, sekitar 12,8 poin per "
        "tahun. Target 50% terlampaui pada 2022 dan lagi sejak 2024. Angka dibatasi 100% karena "
        "garis tren melewati batas itu.",
        "Rasio paten dan hak cipta terhadap jumlah penelitian",
    ),
    "AR5": Narasi(
        "Pada 2026 baru 1 dari 25 program studi yang punya penelitian kerja sama dengan institusi "
        "luar negeri. Jika tren 2021–2026 berlanjut, angkanya sekitar 10% pada 2029. Agar target "
        "tercapai, perlu sekitar 15 poin per tahun, sedangkan tren saat ini 1,4 poin per tahun.",
        "Program studi dengan penelitian kerja sama institusi luar negeri",
        "1 dari 25 program studi",
    ),
}
