"""Bagian-bagian halaman Tinjau hasil bacaan SK."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.domain.kelola_data import BarisSk, HasilBacaSk
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pesan import tunda_pesan
from final_project_app.komponen.pilihan import KUNCI_TAB
from final_project_app.komponen.tabel import Kolom, tabel_interaktif
from final_project_app.komponen.tombol import chip_saring, tombol, tombol_menyusul
from final_project_app.komponen.umum import chip
from final_project_app.util.format import format_angka

KUNCI_PILIHAN = "pilihan-ketua-sk"
KUNCI_SEMUA = "tampilkan-semua-sk"


def alamat_kelola(tab: str) -> dict[str, str]:
    return {**parameter_unit(), KUNCI_TAB: tab}


# ---------- Data SK ----------


def kartu_data_sk(sk: HasilBacaSk) -> None:
    """Data SK hasil bacaan yang masih bisa diperbaiki staf sebelum disimpan."""
    with st.container(key="kartu-bayangan-data-sk"):
        with st.container(key="kepala-data-sk", horizontal=True, vertical_alignment="center"):
            tampil(teks("Data SK", "t-h3", "h2"))
            tampil(chip("Perlu ditinjau", "peringatan"), lebar="content")
            tombol_menyusul("Buka PDF", "buka-pdf", varian="garis")
        with st.container(key="isian-data-sk", horizontal=True, wrap=False):
            st.text_input("Nomor SK", sk.nomor, key="panah-nomor-sk")
            st.text_input("Tanggal SK", sk.tanggal, key="panah-tanggal-sk")
            _pilihan("Tahun kegiatan", ["2026", "2025", "2024"], sk.tahun)
            _pilihan("Jenis kegiatan", ["Penelitian", "Pengabdian kepada Masyarakat"], sk.jenis)
        with st.container(key="skema-sk", horizontal=True, vertical_alignment="bottom"):
            _pilihan(
                "Skema",
                ["Penelitian Lokal - Skema Terapan", "Penelitian Lokal - Skema Dasar"],
                sk.skema,
                width=420,
            )
            tampil(
                Markup('<p class="deret j8 t-kecil redup">Penanda skema: {}</p>').format(
                    chip("Belum ada penanda", "peringatan")
                ),
                lebar="content",
            )
            with st.container(key="tautan-atur-skema", width="content"):
                st.page_link(
                    rute.KELOLA_DATA.berkas,
                    label="Atur di Skema & penanda →",
                    query_params=alamat_kelola("Skema & penanda"),
                )


def _pilihan(label: str, opsi: list[str], terpilih: str, **pilihan) -> None:
    st.selectbox(label, opsi, opsi.index(terpilih), filter_mode=None, **pilihan)


# ---------- Baris kegiatan ----------


def _pilihan_ketua() -> dict[str, str]:
    """Nama dosen yang dipilih staf untuk baris yang punya beberapa kandidat."""
    return st.session_state.setdefault(KUNCI_PILIHAN, {})


def _dosen_cocok(baris: BarisSk) -> str | None:
    return baris.dosen or _pilihan_ketua().get(baris.judul)


def _perlu_dipilih(baris: BarisSk) -> bool:
    return bool(baris.kandidat) and not _dosen_cocok(baris)


def _tidak_dikenali(baris: BarisSk) -> bool:
    return not baris.dosen and not baris.kandidat


def ringkasan_baris(sk: HasilBacaSk) -> None:
    perlu_dipilih = sum(map(_perlu_dipilih, sk.baris))
    tidak_dikenali = sum(map(_tidak_dikenali, sk.baris))
    semua = st.session_state.get(KUNCI_SEMUA, False)
    with st.container(key="ringkasan-baris-sk", horizontal=True, vertical_alignment="center"):
        tampil(
            Markup(
                '<div class="deret j8"><h2 class="t-h3">{} baris terbaca</h2>{}{}{}</div>'
            ).format(
                sk.jumlah_baris,
                chip(f"{sk.jumlah_cocok + len(_pilihan_ketua())} ketua cocok", "sukses"),
                chip(f"{perlu_dipilih} perlu dipilih", "peringatan"),
                chip(f"{tidak_dikenali} tidak dikenali", "bahaya"),
            )
        )
        tampil(teks("Tampilkan:", "t-kecil redup"), lebar="content")
        for label, nilai in (
            (f"Perlu perhatian ({perlu_dipilih + tidak_dikenali})", False),
            (f"Semua ({sk.jumlah_baris})", True),
        ):
            chip_saring(
                label,
                f"baris-{nilai}",
                aktif=semua == nilai,
                saat_klik=lambda nilai=nilai: st.session_state.update({KUNCI_SEMUA: nilai}),
            )


def tabel_baris(sk: HasilBacaSk) -> int:
    """Menampilkan baris hasil bacaan. Mengembalikan jumlah kegiatan yang akan disimpan."""
    dilewati = []

    def kotak_simpan(baris: BarisSk) -> None:
        if not st.checkbox(
            f"Simpan {baris.judul}",
            not _tidak_dikenali(baris),
            key=f"simpan-{baris.judul}",
            label_visibility="collapsed",
        ):
            dilewati.append(baris)

    kolom = [
        Kolom("", 24, kotak_simpan),
        Kolom("Judul kegiatan", 406, lambda b: b.judul),
        Kolom("Ketua (tertulis di SK)", 190, lambda b: b.ketua),
        Kolom("Dicocokkan ke dosen", 260, _hasil_pencocokan),
        Kolom("Dana", 110, lambda b: f"Rp{format_angka(b.dana)}", rata="kanan"),
    ]
    tabel_interaktif(
        "sk",
        kolom,
        sk.baris,
        sorot=lambda baris: "peringatan" if _perlu_dipilih(baris) else None,
    )
    return sk.jumlah_baris - len(dilewati)


def _hasil_pencocokan(baris: BarisSk) -> Markup | None:
    if dosen := _dosen_cocok(baris):
        return Markup('<span class="deret j8">{}{}</span>').format(chip("Cocok", "sukses"), dosen)
    if _tidak_dikenali(baris):
        return Markup(
            '<div class="tumpuk j4"><span>{}</span><span class="t-kecil redup">Disimpan sebagai '
            "teks nama ketua; bisa ditautkan nanti.</span></div>"
        ).format(chip("Tidak dikenali", "bahaya"))
    _pilih_kandidat(baris)
    return None


def _pilih_kandidat(baris: BarisSk) -> None:
    with st.container(key=f"kandidat-{baris.judul}"):
        tampil(
            Markup('<p class="deret j8 t-kecil redup">{}{} kandidat nama mirip</p>').format(
                chip("Pilih", "peringatan"), len(baris.kandidat)
            )
        )
        with st.container(key=f"nama-kandidat-{baris.judul}", horizontal=True):
            tampil(teks("Pilih:", "t-kecil redup"), lebar="content")
            for nomor, nama in enumerate(baris.kandidat):
                if nomor:
                    tampil(teks("·", "t-kecil redup"), lebar="content")
                st.button(
                    nama,
                    key=f"kandidat-{baris.judul}-{nama}",
                    type="tertiary",
                    on_click=_pilihan_ketua().update,
                    args=({baris.judul: nama},),
                )


def aksi_simpan(jumlah: int) -> None:
    with st.container(
        key="aksi-simpan-sk", horizontal=True, vertical_alignment="center", wrap=False
    ):
        tampil(
            teks(
                'Baris yang dicentang disimpan sebagai kegiatan dengan sumber "Dokumen" dan '
                "tertaut ke SK ini. Prodi dan research group kegiatan mengikuti ketua pada tahun "
                "2026. Judul contoh.",
                "t-kecil redup",
            )
        )
        gagal = tombol("Tandai gagal", "tandai-gagal", varian="garis")
        simpan = tombol(f"Simpan {jumlah} kegiatan", "simpan-sk")
    if gagal or simpan:
        tunda_pesan(f"{jumlah} kegiatan tersimpan" if simpan else "SK ditandai gagal")
        st.switch_page(rute.KELOLA_DATA.berkas, query_params=alamat_kelola("Dokumen SK"))
