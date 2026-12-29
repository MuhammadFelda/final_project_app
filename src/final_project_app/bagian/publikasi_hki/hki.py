"""Tab HKI."""

from final_project_app.bagian.kegiatan_luaran import kartu_daftar, kartu_per_tahun
from final_project_app.bagian.publikasi_hki.umum import saringan_luaran
from final_project_app.domain.unit import Unit
from final_project_app.grafik.per_tahun import Seri
from final_project_app.komponen.tabel import Kolom, teks_potong
from final_project_app.komponen.umum import baris_kpi
from final_project_app.publikasi_hki.data import ambil_hki
from final_project_app.warna import ABU, AMBER, BIRU

KOLOM = [
    Kolom("Tahun", 48, lambda h: h.tahun),
    Kolom("Judul", 390, lambda h: teks_potong(h.judul), kelas="sedang"),
    Kolom("Kategori", 124, lambda h: h.kategori),
    Kolom("Sumber", 130, lambda h: teks_potong(h.sumber)),
    Kolom("Inventor PENS", 220, lambda h: teks_potong(h.inventor, h.semua_inventor)),
]
WARNA = (BIRU, AMBER, ABU)


def tampilkan(unit: Unit) -> None:
    data = ambil_hki(unit)
    baris_kpi(data.kpi)
    kartu_per_tahun(
        "hki",
        "HKI per tahun menurut kategori",
        [Seri(jenis, w, n) for (jenis, n), w in zip(data.per_tahun.items(), WARNA, strict=True)],
        "Satu HKI dihitung sekali walau dimiliki beberapa dosen.",
    )
    saringan = saringan_luaran()
    kartu_daftar(
        "hki",
        "HKI",
        KOLOM,
        [
            h
            for h in data.daftar
            if saringan.cocok_tahun(h.tahun) and saringan.cocok_teks(h.judul, h.semua_inventor)
        ],
        saringan,
        "Kolom Inventor PENS berasal dari pemadanan nama.",
    )
