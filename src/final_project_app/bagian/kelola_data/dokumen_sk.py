"""Tab Dokumen SK: unggah SK dan daftar dokumen yang sudah masuk."""

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.data.kelola_data import ambil_dokumen_sk
from final_project_app.domain.kelola_data import DokumenSk, StatusDokumen
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.tabel import Kolom, tabel_interaktif
from final_project_app.komponen.tombol import tombol, tombol_menyusul
from final_project_app.komponen.umum import callout, chip
from final_project_app.komponen.unggah import area_unggah

OTOMATIS = "Dideteksi otomatis"
JENIS = [OTOMATIS, "Penelitian", "Pengabdian kepada Masyarakat"]
SKEMA = [
    OTOMATIS,
    "Penelitian Lokal - Skema Terapan",
    "Penelitian Lokal - Skema Dasar",
    "Pengabdian kepada Masyarakat Mandiri",
    "Pengabdian kepada Masyarakat Penugasan",
]
WARNA_STATUS = {
    StatusDokumen.DIPROSES: "info",
    StatusDokumen.PERLU_DITINJAU: "peringatan",
    StatusDokumen.SELESAI: "sukses",
    StatusDokumen.GAGAL: "bahaya",
}


def _nama_dokumen(dokumen: DokumenSk) -> Markup:
    return Markup('<p class="t-body semi">{}</p><p class="keterangan-sel {}">{}</p>').format(
        dokumen.nama_file,
        "merah" if dokumen.status == StatusDokumen.GAGAL else "",
        dokumen.keterangan,
    )


def _tombol_aksi(dokumen: DokumenSk) -> None:
    key = dokumen.nama_file
    if dokumen.status == StatusDokumen.PERLU_DITINJAU:
        if tombol("Tinjau", f"tinjau-{key}"):
            st.switch_page(rute.TINJAU_SK.berkas, query_params=parameter_unit())
    elif dokumen.status == StatusDokumen.SELESAI:
        tombol_menyusul("Lihat", f"lihat-{key}", varian="garis")
    elif dokumen.status == StatusDokumen.GAGAL:
        tombol_menyusul("Ulangi", f"ulangi-{key}", varian="garis")


KOLOM = [
    Kolom("Dokumen", 294, _nama_dokumen),
    Kolom("Tahun", 52, lambda d: d.tahun or "—"),
    Kolom("Jenis", 130, lambda d: d.jenis or "—"),
    Kolom("Skema", 170, lambda d: d.skema or "—"),
    Kolom("Status", 110, lambda d: chip(d.status, WARNA_STATUS[d.status])),
    Kolom("Hasil", 120, lambda d: d.hasil or "—"),
    Kolom("", 90, _tombol_aksi, rata="kanan"),
]


def tampilkan() -> None:
    _kartu_unggah()
    tampil(_alur_status())
    tampil(
        callout(
            "SK_Penelitian_Dasar_2025.pdf tidak diunggah ulang",
            "File ini sama persis dengan dokumen yang diunggah 2 Des 2026. Buka dokumen lama bila "
            "perlu memperbaiki hasilnya.",
            "peringatan",
        )
    )
    tabel_interaktif(
        "dokumen",
        KOLOM,
        ambil_dokumen_sk(),
        sorot=lambda d: "primer" if d.status == StatusDokumen.PERLU_DITINJAU else None,
    )
    tampil(
        teks(
            "Nama file dan nomor SK contoh untuk prototipe. Kegiatan dari SK tercatat dengan "
            'sumber "Dokumen" dan tertaut ke SK-nya.',
            "t-kecil redup",
        )
    )


def _kartu_unggah() -> None:
    with st.container(key="kartu-bayangan-unggah-sk"):
        tampil(teks("Unggah SK penelitian atau pengabdian", "t-h3", "h2"))
        with st.container(key="isi-unggah-sk", horizontal=True, wrap=False):
            files = area_unggah(
                "sk",
                "Seret PDF SK ke sini atau klik untuk memilih",
                [
                    "PDF · maks. 10 MB · boleh beberapa file sekaligus",
                    "File yang sama persis (sidik SHA-256) ditolak otomatis agar kegiatan tidak "
                    "tercatat dua kali.",
                ],
                jenis="pdf",
                nama_ikon="unduh",
                ukuran_ikon=24,
                beberapa=True,
            )
            with st.container(key="isian-sk", width=320):
                tampil(
                    teks("Opsional: membantu pembacaan bila SK tidak menyebutnya.", "t-kecil redup")
                )
                st.selectbox("Jenis kegiatan", JENIS, filter_mode=None)
                st.selectbox("Skema", SKEMA, filter_mode=None)
                if tombol("Unggah & baca SK", "unggah-sk", width="stretch"):
                    st.toast("SK diunggah · sedang dibaca" if files else "Pilih PDF SK lebih dulu")


def _alur_status() -> Markup:
    alur = Markup("<span>→</span>").join(
        [
            chip("Diunggah"),
            *(
                chip(status, WARNA_STATUS[status])
                for status in StatusDokumen
                if status != StatusDokumen.GAGAL
            ),
        ]
    )
    return Markup(
        '<div class="alur-status t-kecil redup"><span>Alur status</span>{}<span>atau</span>{}'
        "<span>Tidak ada kegiatan yang tersimpan sebelum staf meninjau hasil bacaan.</span></div>"
    ).format(alur, chip(StatusDokumen.GAGAL, "bahaya"))
