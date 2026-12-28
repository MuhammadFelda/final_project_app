"""Tab Dosen & prodi: daftar dosen dan rincian dosen yang dipilih."""

import streamlit as st
from markupsafe import Markup

from final_project_app.data.kelola_data import ambil_dosen
from final_project_app.domain.kelola_data import DataDosen, Dosen, RiwayatProdi
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.pesan import UNDUH_EXCEL
from final_project_app.komponen.tabel import Kolom, tabel, tabel_interaktif
from final_project_app.komponen.tombol import chip_saring, tombol_menyusul, tombol_unduh
from final_project_app.komponen.umum import chip

KUNCI_KATEGORI = "kategori-dosen"
KUNCI_TERPILIH = "dosen-terpilih"
SEMUA_PRODI = "Semua program studi"

KOLOM = [
    Kolom(
        "Nama dosen",
        228,
        lambda d: Markup('<p>{}</p><p class="keterangan-sel">{}</p>').format(d.nama, d.jabatan),
    ),
    Kolom("Program studi saat ini", 220, lambda d: d.prodi),
    Kolom("Status", 150, lambda d: chip(d.label_status, d.warna_status)),
]
KOLOM_RG = [
    Kolom("Tahun", 56, lambda k: k.tahun),
    Kolom("Research group", 166, lambda k: k.nama),
    Kolom("Peran", 70, lambda k: chip(k.peran, "primer" if k.peran == "Ketua" else "netral")),
]


def tampilkan() -> None:
    data = ambil_dosen()
    _saringan_status(data)
    hasil = _saringan_dosen(data)
    nama_terpilih = st.session_state.get(KUNCI_TERPILIH, data.daftar[0].nama)
    terpilih = next(dosen for dosen in data.daftar if dosen.nama == nama_terpilih)

    with st.container(key="daftar-dan-rincian", horizontal=True, wrap=False):
        with st.container(key="daftar-dosen"):
            tabel_interaktif(
                "dosen",
                KOLOM,
                hasil,
                sorot=lambda dosen: "primer" if dosen == terpilih else None,
                pilih_baris=_pilih,
                label_baris=lambda dosen: f"Lihat {dosen.nama}",
            )
            tampil(
                teks(
                    f"Menampilkan {len(hasil)} dari {data.total} dosen · klik baris untuk melihat "
                    'riwayat. Status selain Aktif tidak masuk penyebut "dosen aktif".',
                    "t-kecil redup",
                )
            )
        _rincian_dosen(terpilih)


def _pilih(dosen: Dosen) -> None:
    st.session_state[KUNCI_TERPILIH] = dosen.nama


def _saringan_status(data: DataDosen) -> None:
    aktif = st.session_state.get(KUNCI_KATEGORI)

    def pilih(kategori: str | None):
        return lambda: st.session_state.update({KUNCI_KATEGORI: kategori})

    with st.container(key="saringan-status", horizontal=True, vertical_alignment="center"):
        tampil(teks("Status", "t-kecil redup"), lebar="content")
        chip_saring(f"Semua · {data.total}", "semua", aktif=not aktif, saat_klik=pilih(None))
        for kategori in data.kategori:
            chip_saring(
                f"{kategori.label} · {kategori.jumlah}",
                kategori.label,
                aktif=aktif == kategori.label,
                warna=kategori.warna,
                saat_klik=pilih(kategori.label),
            )


def _saringan_dosen(data: DataDosen) -> list[Dosen]:
    with st.container(key="saringan-dosen", horizontal=True, vertical_alignment="bottom"):
        kata_kunci = st.text_input(
            "Cari dosen",
            key="panah-cari-dosen",
            placeholder="Nama, NIDN atau NIP",
            live=True,
            width=320,
        )
        prodi = st.selectbox(
            "Program studi saat ini",
            [SEMUA_PRODI, *dict.fromkeys(dosen.prodi for dosen in data.daftar)],
            width=300,
            filter_mode=None,
        )
        tombol_unduh("Unduh Excel", "excel", UNDUH_EXCEL, ikon="unduh")
        tombol_menyusul("Tambah dosen", "dosen")
    kategori = st.session_state.get(KUNCI_KATEGORI)
    return [
        dosen
        for dosen in data.daftar
        if kata_kunci.strip().lower() in dosen.nama.lower()
        and kategori in (None, dosen.kategori)
        and prodi in (SEMUA_PRODI, dosen.prodi)
    ]


# ---------- Rincian dosen ----------


def _rincian_dosen(dosen: Dosen) -> None:
    with st.container(key="kartu-bayangan-rincian-dosen", width=400):
        tampil(
            Markup(
                '<header class="deret renggang"><div class="tumpuk j2"><h2 class="t-h3">{}</h2>'
                '<p class="t-kecil redup">NIDN —&nbsp; ·&nbsp; NIP —</p></div>{}</header>'
            ).format(dosen.nama, chip(dosen.label_status, dosen.warna_status))
        )
        with st.container(key="riwayat-prodi"):
            tampil(
                Markup(
                    '<div class="tumpuk j10"><h3 class="t-label redup">RIWAYAT PROGRAM STUDI</h3>{}'
                    "</div>"
                ).format(gabung(_baris_riwayat(riwayat) for riwayat in dosen.riwayat_prodi))
            )
            tombol_menyusul("Catat pindah prodi", "pindah-prodi", varian="garis")
            tampil(
                teks(
                    "Baris lama ditutup otomatis, baris baru dibuka. Kegiatan tahun sebelumnya "
                    "tetap dihitung untuk prodi lama.",
                    "t-kecil redup",
                )
            )
        tampil(
            Markup(
                '<div class="tumpuk j10"><h3 class="t-label redup">RESEARCH GROUP (PER TAHUN SK)'
                "</h3>{}</div>"
            ).format(
                tabel(
                    KOLOM_RG,
                    dosen.research_group,
                    "bergaris",
                    pesan_kosong="Belum ada data keanggotaan.",
                )
            )
        )
        tampil(teks("Contoh data untuk prototipe.", "t-kecil redup"))


def _baris_riwayat(riwayat: RiwayatProdi) -> Markup:
    return Markup(
        '<div class="riwayat-prodi {}"><i></i><div class="tumpuk j2"><p class="t-body semi">{}</p>'
        '<p class="t-kecil redup">{}</p></div>{}</div>'
    ).format(
        "berlaku" if riwayat.berlaku else "",
        riwayat.prodi,
        riwayat.masa,
        chip("Berlaku", "primer") if riwayat.berlaku else "",
    )
