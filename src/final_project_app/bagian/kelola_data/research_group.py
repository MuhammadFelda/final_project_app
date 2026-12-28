"""Tab Research group: susunan anggota menurut SK tiap tahun."""

import streamlit as st
from markupsafe import Markup

from final_project_app.data.kelola_data import ambil_susunan_rg
from final_project_app.domain.kelola_data import SusunanRg
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.pilihan import segmen
from final_project_app.komponen.tabel import Kolom, tabel_interaktif
from final_project_app.komponen.tombol import tombol_menyusul
from final_project_app.komponen.umum import callout

KUNCI_TERPILIH = "research-group-terpilih"
# SK 2021 dan 2022 belum ada. Dua tombol pertama ini dimatikan lewat CSS (st-key-tahun-sk) karena
# st.segmented_control belum bisa mematikan sebagian pilihan.
TAHUN_SK = [2021, 2022, 2023, 2024, 2025]
RINGKASAN = [
    ("Research group 2025", "45", "SK penetapan RG 2025 (sama dengan 2023 dan 2024)", ""),
    ("Dosen tergabung", "215", "216 kursi anggota, 1 dosen tercatat ganda", ""),
    ("Ketua berganti dari 2024", "3", "Knowing, IRIT, dan SEGA", "amber"),
]
KOLOM = [
    Kolom("Research group", 176, lambda rg: rg.nama),
    Kolom("Ketua 2025", 160, lambda rg: rg.ketua),
    Kolom("Anggota", 70, lambda rg: rg.anggota, rata="kanan"),
    Kolom("Perubahan dari 2024", 200, lambda rg: rg.perubahan),
]


def tampilkan() -> None:
    data = ambil_susunan_rg()
    with st.container(key="pilihan-tahun-sk", horizontal=True, vertical_alignment="center"):
        segmen("Tahun SK", TAHUN_SK, "tahun-sk", default=TAHUN_SK[-1])
        tombol_menyusul("Salin susunan 2024", "salin-susunan", varian="garis")
        tombol_menyusul("Tambah research group", "research-group")
    tampil(_ringkasan())
    tampil(
        callout(
            "1 dosen tercatat di dua research group tahun 2025",
            "Aturan satu dosen satu research group per tahun dilanggar sejak SK 2023. Pilih satu "
            "research group untuk dosen ini agar AR9 dan AR10 tidak menghitungnya dua kali.",
            "peringatan",
        )
    )
    terpilih = st.session_state.get(KUNCI_TERPILIH, data.daftar[0].nama)
    with st.container(key="daftar-dan-rincian", horizontal=True, wrap=False):
        with st.container(key="daftar-research-group"):
            tabel_interaktif(
                "rg",
                KOLOM,
                data.daftar,
                sorot=lambda rg: "primer" if rg.nama == terpilih else None,
                pilih_baris=_pilih,
                label_baris=lambda rg: f"Lihat {rg.nama}",
            )
            tampil(
                teks(
                    f"Menampilkan {len(data.daftar)} dari 45 research group · data SK resmi 2025 "
                    "(berkas Drive skripsi) · klik baris untuk melihat dan mengubah anggota.",
                    "t-kecil redup",
                )
            )
        _perlu_diperbaiki(data.perlu_diperbaiki)


def _pilih(research_group: SusunanRg) -> None:
    st.session_state[KUNCI_TERPILIH] = research_group.nama


def _ringkasan() -> Markup:
    return Markup('<div class="petak petak-3 rata-atas">{}</div>').format(
        gabung(
            Markup(
                '<div class="kartu kartu-bayangan kartu-ringkasan"><span class="t-kecil redup">{}'
                '</span><span class="t-h2 {}">{}</span><span class="t-kecil redup">{}</span></div>'
            ).format(label, kelas, nilai, catatan)
            for label, nilai, catatan, kelas in RINGKASAN
        )
    )


def _perlu_diperbaiki(daftar: list[tuple[str, str]]) -> None:
    with st.container(key="kartu-bayangan-perlu-diperbaiki", width=380):
        tampil(teks(f"Perlu diperbaiki ({len(daftar)})", "t-h3", "h2"))
        for nomor, (nama, keterangan) in enumerate(daftar):
            with st.container(key=f"kotak-perbaikan-{nomor}"):
                tampil(teks(nama, "t-body semi"))
                tampil(teks(keterangan, "t-kecil redup"))
                tombol_menyusul("Pilih salah satu", f"pilih-rg-{nomor}", varian="garis")
        tampil(
            teks(
                "Ketua tiap RG juga harus unik per tahun: satu nama RG hanya punya satu ketua. SK "
                "2021 dan 2022 belum ada, jadi AR10 tahun itu belum bisa dihitung.",
                "t-kecil redup",
            )
        )
