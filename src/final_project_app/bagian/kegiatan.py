"""Formulir tambah kegiatan. Hasilnya baru disimpan selama sesi berjalan."""

import streamlit as st

from final_project_app.domain.kegiatan import PENELITIAN, PENGABDIAN, Kegiatan
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pesan import tunda_pesan
from final_project_app.komponen.tombol import tombol_formulir

_KUNCI = "kegiatan-tambahan"

JENIS = {"Penelitian": PENELITIAN, "Pengabdian kepada Masyarakat": PENGABDIAN}
SKEMA = [
    "Pengabdian kepada Masyarakat Mandiri",
    "Pengabdian kepada Masyarakat Penugasan",
    "Penelitian Lokal - Skema Terapan",
    "Penelitian Lokal - Skema Dasar",
]
KETUA = ["Amang Sudarsono", "Andhik Ampuh Yunanto", "I Gede Puja Astawa", "Riyanto Sigit"]


def kegiatan_tambahan() -> list[Kegiatan]:
    return st.session_state.setdefault(_KUNCI, [])


@st.dialog("Tambah kegiatan Penelitian & Pengabdian", width=560)
def formulir_kegiatan() -> None:
    """Isian awalnya contoh dari Figma. Kosongkan saat formulir tersambung ke data asli."""
    with (
        st.container(key="isian-kecil-kegiatan"),
        st.form("tambah-kegiatan", border=False, enter_to_submit=False),
    ):
        tampil(
            teks(
                "Kegiatan baru tersimpan sebagai data manual dan tidak terhapus saat data impor "
                "dimuat ulang.",
                "t-13 redup",
            )
        )
        judul = st.text_input("Judul", "Pelatihan Pemrograman IoT untuk Guru SMK Mitra")
        with st.container(key="isian-tiga", horizontal=True, wrap=False):
            jenis = st.selectbox("Jenis", list(JENIS), index=1, filter_mode=None)
            tahun = st.text_input("Tahun", "2025", max_chars=4)
            st.text_input("Dana disetujui (Rp)", "15.000.000")
        with st.container(key="isian-dua", horizontal=True, wrap=False):
            skema = st.selectbox("Skema (hanya yang sudah bertanda)", SKEMA, filter_mode=None)
            ketua = st.selectbox("Ketua (data dosen)", KETUA, filter_mode=None)
        st.text_input("Mitra (opsional)", "SMK Negeri 2 Surabaya")
        with st.container(key="aksi-formulir", horizontal=True, horizontal_alignment="right"):
            batal = tombol_formulir("Batal", "batal", varian="netral")
            simpan = tombol_formulir("Simpan kegiatan", "simpan")

    if batal:
        st.rerun()
    if simpan:
        if not judul.strip() or not tahun.isdigit():
            st.toast("Isi judul dan tahun kegiatan lebih dulu")
            return
        kegiatan_tambahan().insert(0, Kegiatan(int(tahun), judul, JENIS[jenis], skema, ketua))
        tunda_pesan("Kegiatan tersimpan · daftar diperbarui")
        st.rerun()
