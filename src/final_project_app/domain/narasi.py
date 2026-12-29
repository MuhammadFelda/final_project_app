"""Kalimat penjelas capaian yang disusun dari angkanya."""

from itertools import groupby

from final_project_app.domain.capaian import Capaian, Narasi
from final_project_app.domain.indikator import TAHUN_TARGET
from final_project_app.domain.periode import tulis_rentang
from final_project_app.util.format import format_desimal, format_persen, gabung_daftar


def kalimat_umum(capaian: Capaian) -> str:
    return (
        f"Jika tren {_rentang_historis(capaian)} berlanjut, nilainya sekitar "
        f"{format_persen(capaian.proyeksi, 1)} pada {TAHUN_TARGET}. {_kebutuhan(capaian)}"
    )


def narasi_lbe4(capaian: Capaian) -> Narasi:
    return Narasi(
        f"Jika tren {_rentang_historis(capaian)} berlanjut, sekitar "
        f"{format_desimal(capaian.proyeksi, 0)} dari 100 dosen akan punya publikasi di jurnal "
        f"Q1–Q4 pada {TAHUN_TARGET}. {_kebutuhan(capaian)}",
        "Persentase dosen berpublikasi jurnal Q1–Q4",
    )


def narasi_ar4(capaian: Capaian) -> Narasi:
    kemiringan = capaian.deret.kemiringan
    laju = "lebih cepat" if kemiringan >= 0 else "lebih lambat"
    arah = "naik" if kemiringan >= 0 else "turun"
    batas = " Angka dibatasi 100% karena garis tren melewati batas itu."
    return Narasi(
        f"Paten dan hak cipta tumbuh {laju} daripada jumlah penelitian. Rasionya {arah} sekitar "
        f"{format_desimal(abs(kemiringan), 1)} poin per tahun. {_riwayat_target(capaian)}"
        f"{batas if capaian.proyeksi == 100 else ''}",
        "Rasio paten dan hak cipta terhadap jumlah penelitian",
    )


def _rentang_historis(capaian: Capaian) -> str:
    historis = capaian.deret.historis
    return tulis_rentang(historis[0].tahun, historis[-1].tahun)


def _kebutuhan(capaian: Capaian) -> str:
    """Kenaikan per tahun yang dibutuhkan supaya target tercapai, dibanding tren saat ini."""
    aktual = capaian.deret.historis[-1]
    perlu = (capaian.indikator.target - aktual.nilai) / (TAHUN_TARGET - aktual.tahun)
    tren = f"tren saat ini {format_desimal(capaian.deret.kemiringan, 1)} poin per tahun"
    if perlu <= 0:
        return f"Nilai {aktual.tahun} sudah di atas target, dengan {tren}."
    if perlu <= capaian.deret.kemiringan:
        return (
            f"Target tercapai bila kenaikannya sekitar {format_desimal(perlu, 1)} poin per tahun, "
            f"dan {tren}."
        )
    return (
        f"Agar target tercapai, kenaikannya perlu sekitar {format_desimal(perlu, 1)} poin per "
        f"tahun, sedangkan {tren}."
    )


def _riwayat_target(capaian: Capaian) -> str:
    """Tahun-tahun ketika target terlampaui, misalnya "pada 2022 dan sejak 2024"."""
    target, historis = capaian.indikator.target, capaian.deret.historis
    rentang = [
        [titik.tahun for titik in kelompok]
        for terlampaui, kelompok in groupby(historis, key=lambda titik: titik.nilai >= target)
        if terlampaui
    ]
    if not rentang:
        return f"Target {target}% belum pernah terlampaui."
    masih_berjalan = rentang[-1][-1] == historis[-1].tahun
    waktu = [f"pada {tulis_rentang(tahun[0], tahun[-1])}" for tahun in rentang]
    if masih_berjalan:
        waktu[-1] = f"sejak {rentang[-1][0]}"
    return f"Target {target}% terlampaui {gabung_daftar(waktu)}."
