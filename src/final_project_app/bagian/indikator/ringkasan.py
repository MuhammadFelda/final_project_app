"""Bagian-bagian halaman Indikator RIPI."""

from collections.abc import Callable, Sequence

import streamlit as st
from markupsafe import Markup

from final_project_app import rute
from final_project_app.bagian.indikator.gambar import cincin_capaian, mini_tren
from final_project_app.bagian.indikator.pilihan import KUNCI_INDIKATOR, SEMUA_SUMBER
from final_project_app.domain.capaian import Capaian, Status, paling_jauh_dari_target, teks_selisih
from final_project_app.domain.data_dasar import DataDasar
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.kpi import Kpi
from final_project_app.domain.unit import Unit
from final_project_app.kerangka.unit import parameter_unit
from final_project_app.komponen.html import gabung, tampil
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.tombol import tombol
from final_project_app.komponen.umum import lencana_status, tanda
from final_project_app.publikasi_hki.data import ambil_periode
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


def ringkasan_capaian(
    unit: Unit,
    capaian: Sequence[Capaian],
    lihat_perhatian: Callable[[], None],
    *,
    sumber: str = SEMUA_SUMBER,
) -> None:
    """Ringkasan capaian untuk indikator pada sumber data yang sedang dipilih."""
    tercapai = len(_kode_tercapai(capaian))
    perlu_perhatian = sum(1 for item in capaian if item.status == Status.TIDAK_TERCAPAI)
    kelompok = "indikator RIPI" if sumber == SEMUA_SUMBER else f"indikator {sumber}"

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
            if perlu_perhatian:
                tombol(
                    f"Lihat {perlu_perhatian} indikator yang perlu perhatian",
                    "perhatian",
                    ukuran="besar",
                    on_click=lihat_perhatian,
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
    perlu_perhatian = sum(1 for item in capaian if item.status == Status.TIDAK_TERCAPAI)
    menunggu = sum(1 for item in capaian if not item.tersedia)
    terjauh = paling_jauh_dari_target(capaian)
    if terjauh is None:
        return "Data proyeksi untuk indikator pada sumber ini belum tersedia."
    if not perlu_perhatian:
        if menunggu:
            return (
                f"{gabung_daftar(tercapai)} diproyeksikan di atas target pada 2029; "
                f"{sebut_bilangan(menunggu)} indikator lain masih menunggu data."
            )
        return "Semua indikator diproyeksikan di atas target pada 2029."

    kode, target = terjauh.indikator.kode, terjauh.indikator.target
    jumlah = sebut_bilangan(perlu_perhatian).capitalize()
    pembuka = gabung_daftar(tercapai) if tercapai else "Belum ada indikator yang"
    tambahan_menunggu = (
        f" {sebut_bilangan(menunggu).capitalize()} indikator lain masih menunggu data."
        if menunggu
        else ""
    )
    if unit.jenjang == "institusi":
        return (
            f"{pembuka} diproyeksikan di atas target pada 2029. {jumlah} indikator perlu "
            f"perhatian; yang paling jauh adalah {kode} "
            f"(proyeksi {format_persen_ringkas(terjauh.proyeksi, 1)}, target {target}%)."
            f"{tambahan_menunggu}"
        )
    return (
        f"{pembuka.replace(', dan', ' dan')} sudah di atas target. {jumlah} indikator lain perlu "
        f"dorongan; yang paling jauh {kode} ({format_persen(terjauh.ketercapaian, 1)} dari target)."
        f"{tambahan_menunggu}"
    )


def susun_kpi(
    unit: Unit, capaian: Sequence[Capaian], data: DataDasar, *, sumber: str = SEMUA_SUMBER
) -> list[Kpi]:
    institusi = unit.jenjang == "institusi"
    tercapai = _kode_tercapai(capaian)
    terjauh = paling_jauh_dari_target(capaian)
    label_tercapai = (
        "Indikator tercapai 2029" if sumber == SEMUA_SUMBER else f"{sumber} tercapai 2029"
    )
    if tercapai:
        catatan_tercapai = (
            ", ".join(tercapai) if institusi else gabung_daftar(tercapai).replace(", dan", " dan")
        )
    else:
        catatan_tercapai = "Belum ada data" if terjauh is None else "Belum ada"
    if terjauh is None:
        nilai_terjauh, catatan_terjauh = "—", "Data belum tersedia"
    else:
        target = terjauh.indikator.target
        nilai_terjauh = f"{terjauh.indikator.kode} · {format_persen(terjauh.proyeksi)}"
        catatan_terjauh = (
            f"kurang {format_desimal(-terjauh.selisih, 1)} poin dari target {target}%"
            if institusi
            else f"{format_persen(terjauh.ketercapaian, 1)} dari target {target}%"
        )
    return [
        Kpi("target", label_tercapai, f"{len(tercapai)} dari {len(capaian)}", catatan_tercapai),
        Kpi("peringatan", "Paling jauh dari target", nilai_terjauh, catatan_terjauh),
        Kpi(
            "dosen",
            f"Dosen aktif {ambil_periode().akhir}",
            format_angka(data.dosen_aktif),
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


def _nilai_pada(capaian: Capaian, tahun: int) -> str:
    historis = capaian.deret.historis if capaian.tersedia else ()
    return next((format_persen(t.nilai) for t in historis if t.tahun == tahun), "—")


def _ketercapaian(capaian: Capaian) -> Markup | str:
    if not capaian.tersedia:
        return "—"
    return Markup('<span class="semi {}">{}{}</span>').format(
        "hijau" if capaian.tercapai else "merah",
        tanda(capaian.tercapai),
        format_persen(capaian.ketercapaian, 1),
    )


def _kolom_ringkasan(tahun: int) -> list[Kolom]:
    return [
        Kolom("Kode", 90, lambda c: c.indikator.kode),
        Kolom("Indikator", 518, lambda c: c.indikator.nama),
        Kolom(f"Nilai {tahun}", 140, lambda c: _nilai_pada(c, tahun), rata="kanan"),
        Kolom(
            "Proyeksi 2029",
            140,
            lambda c: format_persen(c.proyeksi) if c.tersedia else "—",
            rata="kanan",
        ),
        Kolom("Ketercapaian", 150, _ketercapaian, rata="kanan"),
    ]


def tabel_ringkasan(capaian: Sequence[Capaian]) -> None:
    tampil(tabel(_kolom_ringkasan(ambil_periode().akhir), capaian))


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
