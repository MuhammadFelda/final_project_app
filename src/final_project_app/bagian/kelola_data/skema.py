"""Tab Skema & penanda: skema mana yang dihitung oleh indikator mana."""

import streamlit as st
from markupsafe import Markup

from final_project_app.data.kelola_data import ambil_skema
from final_project_app.domain.indikator import cari_indikator
from final_project_app.domain.kelola_data import (
    AturanPenanda,
    DataSkema,
    Penanda,
    Skema,
    indikator_dari_skema,
)
from final_project_app.komponen.html import tampil, teks
from final_project_app.komponen.pilihan import segmen
from final_project_app.komponen.tabel import Kolom, tabel, tabel_interaktif
from final_project_app.komponen.tombol import tombol, tombol_menyusul
from final_project_app.komponen.umum import callout, chip

KUNCI_PENANDA = "penanda-skema"
SEMUA_JENIS = "Semua"
JENIS = [SEMUA_JENIS, "Penelitian", "Pengabdian kepada Masyarakat"]
LEBAR_PENANDA = {Penanda.KEMITRAAN: 80, Penanda.TEMATIK: 70, Penanda.INTERNASIONAL: 96}


def _teks_jenis(baris: AturanPenanda | Skema) -> Markup:
    return Markup('<span class="jenis-skema">{}</span>').format(baris.jenis)


def _daftar_penanda(aturan: AturanPenanda) -> Markup:
    return Markup('<span class="deret j6">{}</span>').format(
        Markup('<span class="t-kecil redup">atau</span>').join(
            chip(penanda, "primer") for penanda in aturan.penanda
        )
    )


KOLOM_ATURAN = [
    Kolom("Kode", 52, lambda a: teks(a.kode, "t-label biru", "span")),
    Kolom("Indikator", 338, lambda a: cari_indikator(a.kode).nama_lengkap),
    Kolom("Jenis kegiatan", 210, _teks_jenis),
    Kolom("Unit yang dihitung", 150, lambda a: chip(a.unit_dihitung, "info")),
    Kolom("Penanda dihitung", 190, _daftar_penanda),
]


def tampilkan() -> None:
    data = ambil_skema()
    tampil(
        callout(
            "Satu aturan untuk enam indikator",
            "Setiap skema diberi tiga penanda: Kemitraan, Tematik, Internasional. Skema masuk "
            "indikator bila jenis kegiatannya sama dan salah satu penanda yang dihitung indikator "
            "itu bernilai ya. Skema tanpa penanda tidak muncul di formulir kegiatan.",
        )
    )
    tampil(_kartu_aturan(data))
    hasil = _saringan(data)
    tabel_interaktif("skema", _kolom_skema(data), hasil)
    with st.container(
        key="kaki-tabel-skema", horizontal=True, vertical_alignment="center", wrap=False
    ):
        tampil(
            teks(
                f"Menampilkan {len(hasil)} dari {data.total} skema · kolom "
                '"Masuk indikator" dihitung otomatis dari penanda. Jenis "Program Studi" perlu '
                "dicek P3M.",
                "t-kecil redup",
            )
        )
        tombol_menyusul("Tambah skema", "skema", varian="garis")
        if tombol("Simpan penanda", "simpan-penanda"):
            st.toast("Penanda skema tersimpan")


def _kartu_aturan(data: DataSkema) -> Markup:
    return Markup(
        '<section class="kartu kartu-bayangan j12"><header class="deret renggang">'
        '<h2 class="t-h3">Penanda yang dihitung tiap indikator</h2>{}</header>{}'
        '<p class="t-kecil redup">AR10 sesuai RIPI Tabel 4.3: research group dengan penelitian '
        "berbasis kemitraan ATAU tematik, sama dengan aturan basis data.</p>"
        '<p class="t-kecil redup">Nama indikator mengikuti RIPI PENS 2020–2045, Tabel 4.3 (IKU '
        "sub misi Applied Research). AR1 dihitung terhadap total penelitian di program studi.</p>"
        "</section>"
    ).format(chip("Tetap 6 indikator"), tabel(KOLOM_ATURAN, data.aturan, "bergaris"))


# ---------- Penanda tiap skema ----------


def _penanda_skema(skema: Skema) -> set[Penanda]:
    """Penanda yang dicentang staf. Disimpan terpisah supaya tidak hilang saat baris disaring."""
    return st.session_state.setdefault(KUNCI_PENANDA, {}).setdefault(skema.nama, set())


def _saringan(data: DataSkema) -> list[Skema]:
    bertanda = sum(bool(_penanda_skema(skema)) for skema in data.daftar)
    with st.container(key="saringan-skema", horizontal=True, vertical_alignment="center"):
        jenis = segmen("Jenis", JENIS, "jenis-skema", default=SEMUA_JENIS)
        tanpa_penanda = st.checkbox("Hanya skema tanpa penanda", width="stretch")
        tampil(
            chip(
                f"{bertanda} dari {data.total} skema sudah bertanda",
                "sukses" if bertanda else "peringatan",
            ),
            lebar="content",
        )
    return [
        skema
        for skema in data.daftar
        if jenis in (SEMUA_JENIS, skema.jenis) and not (tanpa_penanda and _penanda_skema(skema))
    ]


def _kolom_skema(data: DataSkema) -> list[Kolom]:
    def kotak_penanda(penanda: Penanda):
        def isi(skema: Skema) -> None:
            dimiliki = _penanda_skema(skema)
            st.checkbox(
                f"{penanda} untuk {skema.nama}",
                penanda in dimiliki,
                key=f"penanda-{penanda}-{skema.nama}",
                label_visibility="collapsed",
                on_change=lambda: dimiliki.symmetric_difference_update({penanda}),
            )

        return isi

    def masuk_indikator(skema: Skema) -> Markup:
        dimiliki = _penanda_skema(skema)
        if kode := indikator_dari_skema(skema, dimiliki, data.aturan):
            return chip(" · ".join(kode), "sukses")
        return chip("Tidak ada indikator" if dimiliki else "Tidak di formulir", "peringatan")

    return [
        Kolom("Skema", 290, lambda s: s.nama),
        Kolom("Jenis", 210, _teks_jenis),
        Kolom("Kegiatan", 70, lambda s: s.kegiatan, rata="kanan"),
        *(
            Kolom(penanda, lebar, kotak_penanda(penanda), rata="tengah")
            for penanda, lebar in LEBAR_PENANDA.items()
        ),
        Kolom("Masuk indikator", 150, masuk_indikator),
    ]
