"""Tab Data indikator: unggah nilai indikator dan riwayat prosesnya."""

import streamlit as st
from markupsafe import Markup

from final_project_app.data.kelola_data import ambil_riwayat_proses
from final_project_app.domain.kelola_data import RiwayatProses
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.tombol import tombol
from final_project_app.komponen.umum import tanda
from final_project_app.komponen.unggah import area_unggah

CARA_UNGGAH = "Seret file ke sini atau klik untuk memilih · maks. 10 MB"
BERKAS = {
    "nilai": (
        "Nilai indikator (CSV)",
        "indicator_values.csv · kode_indikator, kode_unit, tahun, nilai",
    ),
    "unit": ("Daftar unit (CSV)", "units.csv · kode, nama, jenjang, kode_induk"),
}


def _hasil(riwayat: RiwayatProses) -> Markup:
    return Markup('<span class="hasil-proses {}">{}{}</span>').format(
        "hijau" if riwayat.berhasil else "merah",
        tanda(riwayat.berhasil),
        "Berhasil" if riwayat.berhasil else "Gagal",
    )


KOLOM = [
    Kolom("Waktu", 200, lambda r: r.waktu),
    Kolom("Sumber", 468, lambda r: r.sumber),
    Kolom("Unit", 90, lambda r: r.unit, rata="kanan"),
    Kolom("Model", 90, lambda r: r.model, rata="kanan"),
    Kolom("Hasil", 190, _hasil, jarak_kiri=32),
]


def tampilkan() -> None:
    with st.container(key="kartu-bayangan-unggah-data"):
        tampil(teks("Unggah data terbaru", "t-h3", "h2"))
        with st.container(key="dua-area-unggah", horizontal=True, wrap=False):
            for key, (judul, kolom) in BERKAS.items():
                area_unggah(
                    key,
                    judul,
                    [kolom, CARA_UNGGAH],
                    jenis="csv",
                    nama_ikon="unggah",
                    ukuran_ikon=28,
                )
        with st.container(key="aksi-proses", horizontal=True, vertical_alignment="center"):
            if tombol("Validasi & proses ulang", "proses"):
                st.toast("Data valid · perhitungan sudah diperbarui")
            tampil(
                teks(
                    "Data diperiksa dulu; bila ada kesalahan, tidak ada yang diubah.",
                    "t-kecil redup",
                )
            )
    tampil(teks("Riwayat proses", "t-h2", "h2"))
    tampil(tabel(KOLOM, ambil_riwayat_proses()))
