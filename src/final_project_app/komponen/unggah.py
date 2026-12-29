"""Area untuk menyeret file atau memilihnya lewat klik."""

import streamlit as st
from markupsafe import Markup

from final_project_app.komponen.html import tampil
from final_project_app.komponen.ikon import ikon
from final_project_app.warna import PRIMER


def area_unggah(
    key: str,
    judul: str,
    keterangan: list[str],
    *,
    jenis: str,
    nama_ikon: str,
    ukuran_ikon: int,
    beberapa: bool = False,
) -> list:
    """Mengembalikan file yang dipilih. Nama file menggantikan `judul` setelah ada yang dipilih."""
    with st.container(key=f"area-unggah-{key}"):
        # Widget aslinya dibuat tembus pandang dan menutupi seluruh area (lihat widget.css).
        hasil = st.file_uploader(
            judul,
            type=jenis,
            accept_multiple_files=beberapa,
            key=f"file-{key}",
            label_visibility="collapsed",
        )
        files = hasil if beberapa else [hasil] if hasil else []
        baris = Markup("").join(
            Markup('<p class="t-kecil redup">{}</p>').format(isi) for isi in keterangan
        )
        tampil(
            Markup('<div class="isi-unggah">{}<p class="t-body semi">{}</p>{}</div>').format(
                ikon(nama_ikon, ukuran_ikon, PRIMER),
                ", ".join(file.name for file in files) or judul,
                baris,
            )
        )
    return files
