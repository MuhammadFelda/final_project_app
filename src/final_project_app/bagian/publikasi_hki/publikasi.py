"""Tab Publikasi."""

from final_project_app.bagian.kegiatan_luaran import kartu_daftar, kartu_per_tahun
from final_project_app.bagian.publikasi_hki.umum import saringan_luaran
from final_project_app.domain.unit import Unit
from final_project_app.grafik.per_tahun import Seri
from final_project_app.komponen.tabel import Kolom, teks_potong
from final_project_app.komponen.umum import baris_kpi
from final_project_app.publikasi_hki.data import ambil_publikasi
from final_project_app.warna import ABU, AMBER, BIRU

KOLOM = [
    Kolom("Tahun", 48, lambda p: p.tahun),
    Kolom("Judul", 350, lambda p: teks_potong(p.judul), kelas="sedang"),
    Kolom("Jenis", 140, lambda p: p.jenis),
    Kolom("Terbitan", 215, lambda p: teks_potong(p.terbitan)),
    Kolom("Dosen PENS", 185, lambda p: teks_potong(p.dosen, p.semua_dosen)),
]
WARNA = (BIRU, AMBER, ABU)


def tampilkan(unit: Unit) -> None:
    data = ambil_publikasi(unit)
    baris_kpi(data.kpi)
    kartu_per_tahun(
        "publikasi",
        "Publikasi per tahun menurut jenis",
        [Seri(jenis, w, n) for (jenis, n), w in zip(data.per_tahun.items(), WARNA, strict=True)],
        "Jenis digolongkan dari jenis dan kuartil terbitan. Satu publikasi dihitung sekali walau "
        "ditulis beberapa dosen.",
    )
    saringan = saringan_luaran()
    kartu_daftar(
        "publikasi",
        "publikasi",
        KOLOM,
        [
            p
            for p in data.daftar
            if saringan.cocok_tahun(p.tahun)
            and saringan.cocok_teks(p.judul, p.terbitan, p.semua_dosen)
        ],
        saringan,
        "Kolom Dosen PENS berasal dari pemadanan nama penulis.",
    )
