"""Proyeksi 12 indikator terhadap target, isi utama Beranda."""

from collections.abc import Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.bagian.indikator.pilihan import KUNCI_SUMBER, pilih_sumber
from final_project_app.domain.capaian import Capaian
from final_project_app.domain.indikator import Sumber
from final_project_app.grafik.proyeksi_gabungan import WARNA_GARIS, grafik_proyeksi_gabungan
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.umum import lencana_status
from final_project_app.util.format import format_desimal, format_persen

KUNCI_SOROT = "indikator-disorot"


@st.fragment
def kartu_proyeksi(per_sumber: dict[Sumber, Sequence[Capaian]]) -> None:
    """Menampilkan grafik dan kartu proyeksi indikator berdasarkan sumber data."""
    with st.container(key="kartu-proyeksi"):
        kepala = st.container(key="kepala-proyeksi", horizontal=True, vertical_alignment="center")
        sumber = pilih_sumber(list(Sumber), _hapus_sorotan)
        daftar = per_sumber[sumber]
        with kepala:
            tampil(
                Markup(
                    '<h2 class="deret j8 t-16 tebal">'
                    "Proyeksi indikator RIPI menuju target 2029</h2>"
                )
            )
            with st.container(key="tautan-proyeksi", width="content"):
                st.page_link(
                    rute.INDIKATOR.berkas,
                    label=f"Lihat indikator {sumber}  →",
                    query_params={**parameter_unit(), KUNCI_SUMBER: sumber},
                )
        disorot = _indikator_disorot(daftar)
        if any(capaian.tersedia for capaian in daftar):
            grafik_proyeksi_gabungan(daftar, disorot.indikator.kode if disorot else None)
        with st.container(key="petak-proyeksi"):
            for capaian, warna in zip(daftar, WARNA_GARIS, strict=True):
                _kotak_indikator(capaian, warna, tersorot=capaian is disorot)
        tampil(teks(_catatan(disorot), "t-12 redup"))


def _indikator_disorot(daftar: Sequence[Capaian]) -> Capaian | None:
    kode = st.session_state.get(KUNCI_SOROT)
    return next((c for c in daftar if c.tersedia and c.indikator.kode == kode), None)


def _hapus_sorotan() -> None:
    st.session_state.pop(KUNCI_SOROT, None)


def _ganti_sorotan(kode: str) -> None:
    """Menekan kotak yang sedang disorot mengembalikan semua garis."""
    if st.session_state.get(KUNCI_SOROT) == kode:
        _hapus_sorotan()
    else:
        st.session_state[KUNCI_SOROT] = kode


def _kotak_indikator(capaian: Capaian, warna: str, *, tersorot: bool) -> None:
    """Keterangan warna garis, ringkasan angka, dan tombol sorot dalam satu kotak."""
    kode = capaian.indikator.kode
    with st.container(key=f"kotak-proyeksi-{kode}"):
        tampil(
            Markup(
                '<div class="kotak-proyeksi{}"><p class="deret renggang"><span class="deret j8">'
                '<i style="background:{}"></i><b class="t-14 tebal">{}</b></span>{}</p>'
                '<p class="t-13">{}</p><p class="t-12 redup">{}</p></div>'
            ).format(
                " tersorot" if tersorot else "",
                warna,
                kode,
                lencana_status(capaian.status),
                capaian.indikator.nama,
                _ringkasan(capaian),
            )
        )
        if capaian.tersedia:
            st.button(
                f"{'Tampilkan semua garis' if tersorot else f'Sorot {kode}'}",
                key=f"lapis-proyeksi-{kode}",
                on_click=_ganti_sorotan,
                args=(kode,),
            )


def _ringkasan(capaian: Capaian) -> Markup | str:
    if not capaian.tersedia:
        return f"Target {capaian.indikator.target}%"
    terakhir = capaian.deret.historis[-1]
    return Markup("{} {} → 2029 <b>{}</b> · target {}%").format(
        terakhir.tahun,
        format_persen(terakhir.nilai, 1),
        format_persen(capaian.proyeksi, 1),
        capaian.indikator.target,
    )


def _catatan(disorot: Capaian | None) -> str:
    if disorot is None:
        return (
            "Garis putus-putus menampilkan proyeksi tren historis hingga 2029. "
            "Pilih salah satu indikator untuk melihat rentang keyakinannya."
        )
    bawah, atas = disorot.deret.proyeksi[-1].ci
    return (
        f"Pita menunjukkan rentang keyakinan 95% {disorot.indikator.kode}, pada 2029 antara "
        f"{format_desimal(bawah, 1)}% dan {format_desimal(atas, 1)}%. Tekan lagi untuk "
        "menampilkan semua garis."
    )
