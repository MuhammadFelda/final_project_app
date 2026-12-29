"""Kerangka yang sama untuk halaman Kegiatan dan setiap tab Publikasi & HKI.

Urutannya: kartu angka, grafik per tahun, saringan, lalu daftar. Saringan diletakkan tepat di atas
daftar karena hanya daftar itu yang berubah.
"""

from collections.abc import Callable, Hashable, Sequence
from typing import Any

import streamlit as st
from markupsafe import Markup

from final_project_app.domain.periode import Periode
from final_project_app.grafik.per_tahun import Seri, grafik_per_tahun
from final_project_app.komponen.daftar import batas_baris, tombol_muat
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.umum import legenda
from final_project_app.util.format import format_angka

TINGGI_TABEL = 480


def kartu_per_tahun(
    nama: str, judul: str, seri: Sequence[Seri], catatan: str, *, persen: bool = False
) -> None:
    warna = legenda([(s.nama, s.warna) for s in seri]) if len(seri) > 1 else ""
    with st.container(key=f"kartu-per-tahun-{nama}"):
        tampil(
            Markup(
                '<header class="deret renggang"><h2 class="t-16 tebal">{}</h2>{}</header>'
            ).format(judul, warna)
        )
        grafik_per_tahun(nama, seri, persen=persen)
        tampil(teks(catatan, "t-12 redup"))


def kartu_saringan(nama: str):
    return st.container(key=f"kartu-isian-kecil-saringan-{nama}")


def cari_teks(label: str, nama: str) -> str:
    return st.text_input(label, key=f"cari-{nama}", placeholder="Ketik kata kunci…", live=True)


def pilih_rentang_tahun(periode: Periode, nama: str) -> tuple[int, int]:
    penuh = (periode.awal, periode.akhir)
    # Kuncinya memuat tahun, supaya pilihan lama tidak terpakai bila rentang datanya berubah.
    kunci = f"rentang-tahun-{nama}-{periode.awal}-{periode.akhir}"
    awal, akhir = st.session_state.get(kunci, penuh)
    return st.slider(f"Rentang tahun: {awal} – {akhir}", *penuh, penuh, key=kunci, width=240)


def kartu_daftar(
    nama: str,
    satuan: str,
    kolom: Sequence[Kolom],
    hasil: Sequence[Any],
    saringan: Hashable,
    catatan: str,
    *,
    jumlah: int | None = None,
    aksi: Callable[[], None] | None = None,
) -> None:
    """Daftar yang dimuat bertahap. `satuan` misalnya "publikasi", dipakai di judul dan jumlahnya.

    `jumlah` diisi bila banyaknya data tidak sama dengan panjang `hasil`. `aksi` menampilkan tombol
    di kanan judul.
    """
    jumlah = len(hasil) if jumlah is None else jumlah
    ditampilkan = hasil[: batas_baris(nama, saringan)]
    with st.container(key=f"kartu-daftar-{nama}"):
        with st.container(
            key=f"kepala-daftar-{nama}", horizontal=True, vertical_alignment="center"
        ):
            tampil(
                Markup(
                    '<header class="deret j10"><h2 class="t-16 tebal">Daftar {}</h2>'
                    '<span class="t-13 redup">{} {}</span></header>'
                ).format(satuan, format_angka(jumlah), satuan)
            )
            if aksi:
                aksi()
        tampil(tabel(kolom, ditampilkan, "ringan", tinggi=TINGGI_TABEL))
        with st.container(key=f"kaki-daftar-{nama}", horizontal=True, vertical_alignment="center"):
            baris = f"Baris 1–{format_angka(len(ditampilkan))} dari {format_angka(jumlah)}. "
            tampil(teks((baris if ditampilkan else "") + catatan, "t-12 redup"))
            tombol_muat(nama, hasil, saringan)
