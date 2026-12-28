"""Bagian-bagian halaman Indikator RIPI."""

from collections.abc import Callable, Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.bagian.indikator.gambar import cincin_capaian, mini_tren
from final_project_app.bagian.indikator.pilihan import KUNCI_INDIKATOR
from final_project_app.domain.capaian import Capaian, paling_jauh_dari_target, teks_selisih
from final_project_app.domain.data_dasar import DataDasar
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.kpi import Kpi
from final_project_app.domain.unit import Unit
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.pesan import UNDUH_PDF
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.tombol import tombol, tombol_unduh
from final_project_app.komponen.umum import lencana_status, tanda
from final_project_app.util.format import (
    format_angka,
    format_desimal,
    format_persen,
    format_persen_ringkas,
    gabung_daftar,
    sebut_bilangan,
)

WARNA_SUMBER = {Sumber.PUBLIKASI_HKI: "aksen", Sumber.PENELITIAN_PENGABDIAN: "primer-terang"}


def _angka(nilai: int | None) -> str:
    return "—" if nilai is None else format_angka(nilai)


def _kode_tercapai(capaian: Sequence[Capaian]) -> list[str]:
    return [item.indikator.kode for item in capaian if item.tercapai]


# ---------- Ringkasan paling atas ----------


def ringkasan_capaian(
    unit: Unit, capaian: Sequence[Capaian], lihat_perhatian: Callable[[], None]
) -> None:
    """`capaian` hanya berisi indikator yang sudah punya angka untuk unit ini."""
    tercapai = len(_kode_tercapai(capaian))
    sisa = len(capaian) - tercapai
    kelompok = "indikator RIPI" if unit.jenjang == "institusi" else "indikator Publikasi & HKI"

    with st.container(
        key="kartu-bayangan-hero", horizontal=True, vertical_alignment="center", wrap=False
    ):
        with st.container(key="isi-hero"):
            tampil(
                Markup(
                    '<div class="tumpuk j12"><p class="label-hero t-badge">PROYEKSI 2029 · {}</p>'
                    '<h1 class="judul-hero">{} dari {} {} diproyeksikan tercapai</h1>'
                    '<p class="t-body redup">{}</p></div>'
                ).format(
                    _label_unit(unit), tercapai, len(capaian), kelompok, _kalimat(unit, capaian)
                )
            )
            with st.container(key="aksi-hero", horizontal=True):
                if sisa:
                    tombol(
                        f"Lihat {sisa} indikator yang perlu perhatian",
                        "perhatian",
                        ukuran="besar",
                        on_click=lihat_perhatian,
                    )
                tombol_unduh(
                    "Unduh laporan PDF", "laporan", UNDUH_PDF, varian="netral", ukuran="besar"
                )
        tampil(cincin_capaian(tercapai, len(capaian)), lebar="content")


def _label_unit(unit: Unit) -> str:
    if unit.jenjang == "institusi":
        return "PENS (INSTITUSI)"
    if unit.jenjang == "departemen":
        return f"{unit.kode} (DEPARTEMEN)"
    return f"{unit.nama.upper()} (PRODI)"


def _kalimat(unit: Unit, capaian: Sequence[Capaian]) -> str:
    tercapai = _kode_tercapai(capaian)
    sisa = len(capaian) - len(tercapai)
    if not sisa:
        return "Semua indikator diproyeksikan di atas target pada 2029."

    terjauh = paling_jauh_dari_target(capaian)
    kode, target = terjauh.indikator.kode, terjauh.indikator.target
    jumlah = sebut_bilangan(sisa).capitalize()
    pembuka = gabung_daftar(tercapai) if tercapai else "Belum ada indikator yang"
    if unit.jenjang == "institusi":
        return (
            f"{pembuka} diproyeksikan di atas target pada 2029. {jumlah} indikator perlu "
            f"perhatian; yang paling jauh adalah {kode} "
            f"(proyeksi {format_persen_ringkas(terjauh.proyeksi, 1)}, target {target}%)."
        )
    return (
        f"{pembuka.replace(', dan', ' dan')} sudah di atas target. {jumlah} indikator lain perlu "
        f"dorongan; yang paling jauh {kode} ({format_persen(terjauh.ketercapaian, 1)} dari target)."
    )


# ---------- Kotak angka ----------


def susun_kpi(unit: Unit, capaian: Sequence[Capaian], data: DataDasar) -> list[Kpi]:
    institusi = unit.jenjang == "institusi"
    tercapai = _kode_tercapai(capaian)
    terjauh = paling_jauh_dari_target(capaian)
    target = terjauh.indikator.target
    return [
        Kpi(
            "target",
            "Indikator tercapai 2029" if institusi else "Publikasi & HKI tercapai 2029",
            f"{len(tercapai)} dari {len(capaian)}",
            ", ".join(tercapai) if institusi else gabung_daftar(tercapai).replace(", dan", " dan"),
        ),
        Kpi(
            "peringatan",
            "Paling jauh dari target",
            f"{terjauh.indikator.kode} · {format_persen(terjauh.proyeksi)}",
            f"kurang {format_desimal(-terjauh.selisih, 1)} poin dari target {target}%"
            if institusi
            else f"{format_persen(terjauh.ketercapaian, 1)} dari target {target}%",
        ),
        Kpi(
            "dosen",
            "Dosen aktif 2025",
            format_angka(unit.dosen_aktif_2025),
            _catatan_dosen(unit, data),
        ),
        Kpi(
            "buku",
            "Data dasar",
            f"{_angka(data.publikasi)} publikasi",
            f"{_angka(data.hki)} HKI · {_angka(data.penelitian)} penelitian",
        ),
    ]


def _catatan_dosen(unit: Unit, data: DataDasar) -> str:
    if unit.jenjang == "institusi":
        return f"4 departemen · {data.jumlah_prodi} prodi"
    if unit.jenjang == "departemen":
        return f"{_angka(data.dosen_tercatat)} tercatat · {data.jumlah_prodi} program studi"
    return unit.nama


# ---------- Kartu tiap indikator ----------


def petak_indikator(daftar: Sequence[Capaian]) -> None:
    with st.container(key="petak-indikator"):
        for capaian in daftar:
            _kartu_indikator(capaian)


def _kartu_indikator(capaian: Capaian) -> None:
    indikator = capaian.indikator
    if capaian.tersedia:
        nilai = format_persen(capaian.proyeksi)
        catatan = f"Proyeksi 2029 · target {indikator.target}% · {teks_selisih(capaian.selisih)}"
        grafik = mini_tren(capaian.deret, indikator.target)
    else:
        nilai = "—"
        catatan = f"Angka per departemen belum tersedia · target 2029: {indikator.target}%"
        grafik = ""

    with st.container(key=f"kotak-indikator-{indikator.kode}", height="stretch"):
        tampil(
            Markup(
                '<div class="kartu-indikator sumber-{warna}"><span class="garis-sumber"></span>'
                '<p class="deret renggang"><span class="t-label redup">{kode}</span>{lencana}</p>'
                '<p class="label-sumber t-badge">{sumber}</p><h3 class="t-body semi">{nama}</h3>'
                '<p class="t-kpi">{nilai}</p><p class="t-kecil redup">{catatan}</p>{grafik}</div>'
            ).format(
                warna=WARNA_SUMBER[indikator.sumber],
                kode=indikator.kode,
                lencana=lencana_status(capaian.status),
                sumber=indikator.sumber,
                nama=indikator.nama_kartu,
                nilai=nilai,
                catatan=catatan,
                grafik=grafik,
            )
        )
        # Tautan ini tidak terlihat dan menutupi seluruh kartu, jadi kartunya bisa diklik.
        st.page_link(
            rute.DETAIL.berkas,
            label=f"Buka detail {indikator.kode}",
            query_params={**parameter_unit(), KUNCI_INDIKATOR: indikator.kode},
        )


# ---------- Tabel dan data dasar ----------


def _nilai_2025(capaian: Capaian) -> str:
    if not capaian.tersedia:
        return "—"
    return next(format_persen(t.nilai) for t in capaian.deret.historis if t.tahun == 2025)


def _ketercapaian(capaian: Capaian) -> Markup | str:
    if not capaian.tersedia:
        return "—"
    return Markup('<span class="semi {}">{}{}</span>').format(
        "hijau" if capaian.tercapai else "merah",
        tanda(capaian.tercapai),
        format_persen(capaian.ketercapaian, 1),
    )


KOLOM_RINGKASAN = [
    Kolom("Kode", 90, lambda c: c.indikator.kode),
    Kolom("Indikator", 518, lambda c: c.indikator.nama),
    Kolom("Nilai 2025", 140, _nilai_2025, rata="kanan"),
    Kolom(
        "Proyeksi 2029",
        140,
        lambda c: format_persen(c.proyeksi) if c.tersedia else "—",
        rata="kanan",
    ),
    Kolom("Ketercapaian", 150, _ketercapaian, rata="kanan"),
]


def tabel_ringkasan(capaian: Sequence[Capaian]) -> None:
    tampil(tabel(KOLOM_RINGKASAN, capaian))


def bar_data_dasar(data: DataDasar) -> None:
    angka = [
        ("dosen", data.dosen_tercatat),
        ("publikasi", data.publikasi),
        ("HKI", data.hki),
        ("penelitian", data.penelitian),
        ("research group", data.research_group),
    ]
    with st.container(key="bar-data-dasar", horizontal=True, vertical_alignment="center"):
        tampil(
            Markup(
                '<p class="angka-dasar"><span class="t-body semi biru">Data dasar unit ini</span>'
                "{}</p>"
            ).format(
                gabung(
                    Markup(
                        '<span><b class="t-h3">{}</b> <span class="t-kecil redup">{}</span></span>'
                    ).format(_angka(nilai), label)
                    for label, nilai in angka
                )
            )
        )
        with st.container(key="tautan-besar-data-luaran", width="content"):
            st.page_link(
                rute.PUBLIKASI_HKI.berkas,
                label="Lihat daftar di Data luaran →",
                query_params=parameter_unit(),
            )
