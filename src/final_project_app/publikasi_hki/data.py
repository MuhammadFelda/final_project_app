"""Satu-satunya pintu data modul Publikasi & HKI. Semua halaman mengambil datanya di sini.

Isinya dibaca dari PostgreSQL. Kuerinya ada di sql.py.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from datetime import date
from typing import Any

import streamlit as st

from final_project_app.basisdata.koneksi import LAMA_SIMPAN, kueri
from final_project_app.domain.asal import KecocokanModel, LogPembersihan, RingkasanLuaran
from final_project_app.domain.capaian import Capaian, Deret, TitikHistoris, TitikProyeksi
from final_project_app.domain.data_dasar import DataDasar
from final_project_app.domain.indikator import Sumber, cari_indikator
from final_project_app.domain.kpi import Kpi
from final_project_app.domain.luaran import (
    DataHki,
    DataPublikasi,
    DataResearchGroup,
    Hki,
    Publikasi,
    ResearchGroup,
)
from final_project_app.domain.periode import Periode
from final_project_app.domain.unit import KODE_INSTITUSI, Unit, unit_anak
from final_project_app.publikasi_hki import sql
from final_project_app.util.format import format_angka, format_persen, format_persen_ringkas

_INSTITUSI = {"sumber": Sumber.PUBLIKASI_HKI, "unit": KODE_INSTITUSI}
_JENIS_PUBLIKASI = {"jurnal": "Jurnal Q1–Q4", "seminar": "Seminar/prosiding", "lainnya": "Lainnya"}
_HKI_LAINNYA = "Desain industri & lainnya"
_JENIS_HKI = {
    "hak cipta": "Hak cipta",
    "paten": "Paten & paten sederhana",
    "paten sederhana": "Paten & paten sederhana",
}
_NAMA_TAMPIL = 2


# ---------- Hasil model ----------


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_deret() -> dict[tuple[str, str], Deret]:
    """Nilai historis dan proyeksi untuk setiap pasangan kode unit dan kode indikator."""
    historis, proyeksi = defaultdict(list), defaultdict(list)
    for b in kueri(sql.HISTORIS):
        titik = TitikHistoris(b["tahun"], b["nilai"], b["galat_loocv"])
        historis[b["unit"], b["indikator"]].append(titik)
    for b in kueri(sql.PROYEKSI):
        ci, pi = (b["ci_bawah"], b["ci_atas"]), (b["pi_bawah"], b["pi_atas"])
        titik = TitikProyeksi(b["tahun"], b["nilai_proyeksi"], ci, pi)
        proyeksi[b["unit"], b["indikator"]].append(titik)
    return {
        (kunci := (b["unit"], b["indikator"])): Deret(
            b["slope"], tuple(historis[kunci]), tuple(proyeksi[kunci])
        )
        for b in kueri(sql.MODEL)
    }


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_kecocokan_model() -> list[KecocokanModel]:
    """Kecocokan model institusi untuk setiap indikator."""
    return [KecocokanModel(**b) for b in kueri(sql.KECOCOKAN, _INSTITUSI)]


# ---------- Daftar luaran ----------


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner="Memuat publikasi…")
def ambil_publikasi(unit: Unit) -> DataPublikasi:
    baris = kueri(sql.PUBLIKASI, _lingkup(unit))
    total = len(baris)
    jenis = Counter(b["jenis"] for b in baris)

    def kpi_jenis(ikon: str, label: str, kode: str) -> Kpi:
        porsi = f"{_persen(jenis[kode], total)} dari publikasi"
        return Kpi(ikon, label, format_angka(jenis[kode]), porsi)

    return DataPublikasi(
        kpi=[
            kpi_jenis("buku", "Jurnal Q1–Q4", "jurnal"),
            kpi_jenis("lampu", "Seminar / prosiding", "seminar"),
            Kpi("buku", "Lainnya", format_angka(jenis["lainnya"]), "jurnal nasional, buku, dll."),
            Kpi("dosen", "Tertaut ke dosen PENS", _tertaut(baris), "pemadanan nama penulis"),
        ],
        per_tahun=_per_tahun(
            _JENIS_PUBLIKASI.values(), ((_JENIS_PUBLIKASI[b["jenis"]], b["tahun"]) for b in baris)
        ),
        daftar=[
            Publikasi(
                b["tahun"],
                b["judul"],
                _JENIS_PUBLIKASI[b["jenis"]]
                + (f" ({b['kuartil']})" if b["jenis"] == "jurnal" else ""),
                b["terbitan"] or "—",
                _ringkas_nama(b["dosen"]),
                ", ".join(b["dosen"] or ()),
            )
            for b in baris
        ],
    )


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner="Memuat HKI…")
def ambil_hki(unit: Unit) -> DataHki:
    baris = kueri(sql.HKI, _lingkup(unit))
    total = len(baris)
    jenis = Counter(b["jenis"] for b in baris)
    paten = jenis["paten"] + jenis["paten sederhana"]
    lainnya = total - paten - jenis["hak cipta"]
    return DataHki(
        kpi=[
            Kpi(
                "buku",
                "Hak cipta",
                format_angka(jenis["hak cipta"]),
                f"{_persen(jenis['hak cipta'], total)} dari HKI",
            ),
            Kpi(
                "lampu",
                "Paten + paten sederhana",
                format_angka(paten),
                f"{jenis['paten']} paten · {jenis['paten sederhana']} paten sederhana",
            ),
            Kpi(
                "buku",
                "Desain industri & lainnya",
                format_angka(lainnya),
                f"{jenis['desain industri']} desain · {jenis['merek']} merek · "
                f"{lainnya - jenis['desain industri'] - jenis['merek']} tata letak",
            ),
            Kpi("dosen", "Tertaut ke dosen PENS", _tertaut(baris), "pemadanan nama inventor"),
        ],
        per_tahun=_per_tahun(
            [*_JENIS_HKI.values(), _HKI_LAINNYA],
            ((_JENIS_HKI.get(b["jenis"], _HKI_LAINNYA), b["tahun"]) for b in baris),
        ),
        daftar=[
            Hki(
                b["tahun"],
                b["judul"],
                b["jenis"].replace("desain tata letak", "tata letak").capitalize(),
                b["sumber"],
                _ringkas_nama(b["dosen"]),
                ", ".join(b["dosen"] or ()),
            )
            for b in baris
        ],
    )


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_research_group() -> DataResearchGroup:
    """Research group yang ada di SK tahun terakhir."""
    baris = kueri(sql.RESEARCH_GROUP)
    ar9 = Capaian(cari_indikator("AR9"), ambil_deret()[KODE_INSTITUSI, "AR9"])
    terakhir = ar9.deret.historis[-1]
    awal, akhir = min(b["tahun_awal"] for b in baris), baris[0]["tahun_akhir"]
    return DataResearchGroup(
        kpi=[
            Kpi("buku", "Research group", str(len(baris)), f"sesuai SK Direktur {awal}–{akhir}"),
            Kpi(
                "lampu",
                f"AR9 tahun {terakhir.tahun}",
                format_persen(terakhir.nilai),
                "berpublikasi bereputasi",
            ),
            Kpi("buku", "Target AR9", f"{ar9.indikator.target}%", "fase Innovative Polytechnic"),
            Kpi(
                "dosen",
                "Proyeksi 2029",
                format_persen_ringkas(ar9.proyeksi),
                "diproyeksikan tercapai" if ar9.tercapai else "diproyeksikan belum tercapai",
            ),
        ],
        ar9_per_tahun={titik.tahun: titik.nilai for titik in ar9.deret.historis},
        daftar=[
            ResearchGroup(nomor, b["nama_rg"], b["tahun_awal"])
            for nomor, b in enumerate(baris, start=1)
        ],
    )


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_jumlah_per_tahun(luaran: str) -> dict[int, int]:
    """Banyaknya "publikasi" atau "hki" setiap tahun."""
    return {b["tahun"]: b["jumlah"] for b in kueri(sql.JUMLAH_PER_TAHUN[luaran])}


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_data_dasar(unit: Unit) -> DataDasar:
    """Jumlah dosen dan luaran di balik angka satu unit."""
    anak = unit_anak(unit.kode)
    prodi = [cucu for item in anak for cucu in unit_anak(item.kode)] or anak
    [jumlah] = kueri(sql.DATA_DASAR, _lingkup(unit))
    return DataDasar(jumlah_prodi=len(prodi), **jumlah)


# ---------- Asal data ----------


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_periode() -> Periode:
    """Tahun data historis."""
    [baris] = kueri(sql.PERIODE, _INSTITUSI)
    return Periode(**baris)


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_tanggal_data() -> date:
    """Tanggal notebook terakhir menghasilkan angka yang sedang ditampilkan."""
    [baris] = kueri(sql.TANGGAL_DATA)
    return baris["tanggal_data"]


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_log_pembersihan() -> list[LogPembersihan]:
    return [LogPembersihan(**b) for b in kueri(sql.PEMBERSIHAN)]


@st.cache_resource(ttl=LAMA_SIMPAN, show_spinner=False)
def ambil_ringkasan_luaran() -> RingkasanLuaran:
    [baris] = kueri(sql.RINGKASAN)
    return RingkasanLuaran(**baris)


# ---------- Fungsi bantu ----------


def _lingkup(unit: Unit) -> dict[str, Any]:
    """Isi untuk `%(unit)s` dan `%(semua)s` di kueri.

    `semua` bernilai benar di tingkat institusi, supaya luaran yang belum tertaut ke dosen ikut
    dihitung.
    """
    return {"unit": unit.kode, "semua": unit.kode == KODE_INSTITUSI}


def _per_tahun(
    semua_jenis: Iterable[str], isi: Iterable[tuple[str, int]]
) -> dict[str, dict[int, int]]:
    """Banyaknya setiap jenis per tahun. `isi` berupa pasangan jenis dan tahun tiap luaran."""
    jumlah = Counter(isi)
    return {
        jenis: {tahun: jumlah[jenis, tahun] for tahun in ambil_periode().tahun}
        for jenis in semua_jenis
    }


def _ringkas_nama(nama: Sequence[str] | None) -> str:
    """["A", "B", "C", "D"] menjadi "A, B +2"."""
    if not nama:
        return "—"
    sisa = len(nama) - _NAMA_TAMPIL
    return ", ".join(nama[:_NAMA_TAMPIL]) + (f" +{sisa}" if sisa > 0 else "")


def _persen(bagian: int, semua: int, desimal: int = 1) -> str:
    return format_persen(bagian / semua * 100 if semua else 0, desimal)


def _tertaut(baris: Sequence[dict[str, Any]]) -> str:
    """Bagian luaran yang nama pembuatnya cocok dengan data dosen."""
    return _persen(sum(bool(b["dosen"]) for b in baris), len(baris), 0)
