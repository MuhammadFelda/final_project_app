"""Halaman Tinjau hasil bacaan SK."""

import streamlit as st

from final_project_app import rute
from final_project_app.bagian.kelola_data.tinjau_sk import (
    aksi_simpan,
    alamat_kelola,
    kartu_data_sk,
    ringkasan_baris,
    tabel_baris,
)
from final_project_app.data.kelola_data import ambil_hasil_baca_sk
from final_project_app.komponen.umum import kepala_halaman

sk = ambil_hasil_baca_sk()

with st.container(key="tautan-kembali", width="content"):
    st.page_link(
        rute.KELOLA_DATA.berkas,
        label="← Kembali ke daftar dokumen SK",
        query_params=alamat_kelola("Dokumen SK"),
    )
kepala_halaman(
    "Tinjau hasil bacaan SK",
    f"{sk.nama_file} · periksa data SK dan tiap baris sebelum disimpan sebagai kegiatan.",
)
kartu_data_sk(sk)
ringkasan_baris(sk)
aksi_simpan(tabel_baris(sk))
