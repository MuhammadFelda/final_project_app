"""Pintu data halaman Beranda."""

from collections import Counter

import streamlit as st

from final_project_app import rute
from final_project_app.basisdata.koneksi import LAMA_SIMPAN
from final_project_app.data.indikator import ambil_semua_capaian
from final_project_app.data.kegiatan import ambil_kegiatan
from final_project_app.domain.beranda import DataBeranda, Tahap, TrenTahunan
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.unit import INSTITUSI
from final_project_app.publikasi_hki.data import ambil_jumlah_per_tahun
from final_project_app.util.format import format_angka


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_beranda() -> DataBeranda:
    kegiatan = ambil_kegiatan()
    publikasi, hki = ambil_jumlah_per_tahun("publikasi"), ambil_jumlah_per_tahun("hki")
    capaian = ambil_semua_capaian(INSTITUSI)
    per_sumber = {sumber: [c for c in capaian if c.indikator.sumber == sumber] for sumber in Sumber}
    tercapai = Counter(c.indikator.sumber for c in capaian if c.tercapai)
    return DataBeranda(
        kegiatan=kegiatan,
        jumlah_publikasi=sum(publikasi.values()),
        jumlah_hki=sum(hki.values()),
        jumlah_indikator=len(capaian),
        tercapai=dict(tercapai),
        tahap=[
            Tahap(
                id="kegiatan",
                label="1 · Kegiatan",
                judul="Penelitian & pengabdian",
                metrik=(
                    ("Penelitian", format_angka(kegiatan.penelitian)),
                    ("Pengabdian", format_angka(kegiatan.pengabdian)),
                ),
                catatan=f"Kegiatan yang diketuai dosen, {kegiatan.periode.historis}",
                tautan="Lihat daftar kegiatan",
                halaman=rute.KEGIATAN.berkas,
                modul="Modul Penelitian & Pengabdian",
            ),
            Tahap(
                id="luaran",
                label="2 · Luaran",
                judul="Publikasi & HKI",
                metrik=(
                    ("Publikasi", format_angka(sum(publikasi.values()))),
                    ("HKI", format_angka(sum(hki.values()))),
                ),
                catatan=f"Hasil kegiatan dosen yang tercatat, {min(publikasi)}–{max(publikasi)}",
                tautan="Telusuri publikasi & HKI",
                halaman=rute.PUBLIKASI_HKI.berkas,
                modul="Modul publikasi & HKI",
            ),
            Tahap(
                id="capaian",
                label="3 · Capaian",
                judul="Indikator kinerja",
                metrik=tuple(
                    (str(sumber), f"{tercapai[sumber]}/{len(daftar)}")
                    for sumber, daftar in per_sumber.items()
                ),
                catatan="Proyeksi 2029 terhadap target RIPI, per sumber data: "
                f"{tercapai.total()} dari {len(capaian)} tercapai",
                tautan="Lihat indikator RIPI",
                halaman=rute.INDIKATOR.berkas,
                modul="Kedua modul",
            ),
        ],
        tren=TrenTahunan(
            penelitian={t.tahun: t.penelitian for t in kegiatan.per_tahun},
            pengabdian={t.tahun: t.pengabdian for t in kegiatan.per_tahun},
            publikasi=publikasi,
            hki=hki,
        ),
        capaian=per_sumber,
    )
