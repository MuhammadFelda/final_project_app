"""Pintu data halaman Publikasi & HKI. Isinya dibaca dari PostgreSQL."""

from collections import Counter
from collections.abc import Sequence

import streamlit as st

from final_project_app.basisdata.koneksi import LAMA_SIMPAN, kueri
from final_project_app.data.indikator import ambil_capaian
from final_project_app.domain.indikator import cari_indikator
from final_project_app.domain.kpi import Kpi
from final_project_app.domain.luaran import (
    DataHki,
    DataPublikasi,
    DataResearchGroup,
    Hki,
    Publikasi,
    PublikasiTahunan,
    ResearchGroup,
)
from final_project_app.domain.unit import INSTITUSI
from final_project_app.util.format import format_angka, format_persen, format_persen_ringkas

_PUBLIKASI = """
    SELECT tahun, judul, jenis, kuartil, terbitan,
           array_agg(nama ORDER BY nama) FILTER (WHERE nama IS NOT NULL) AS dosen
    FROM publikasi LEFT JOIN publikasi_dosen USING (id_publikasi) LEFT JOIN dosen USING (id_dosen)
    GROUP BY id_publikasi ORDER BY id_publikasi
"""
_HKI = """
    SELECT tahun, judul, jenis, sumber,
           array_agg(nama ORDER BY nama) FILTER (WHERE nama IS NOT NULL) AS dosen
    FROM hki LEFT JOIN hki_dosen USING (id_hki) LEFT JOIN dosen USING (id_dosen)
    GROUP BY id_hki ORDER BY id_hki
"""
_RESEARCH_GROUP = """
    SELECT nama_rg, min(tahun) AS tahun_awal, max(tahun) AS tahun_akhir
    FROM research_group GROUP BY nama_rg
    HAVING max(tahun) = (SELECT max(tahun) FROM research_group)
    ORDER BY nama_rg
"""
_LABEL_JENIS = {"jurnal": "Jurnal Q1–Q4", "seminar": "Seminar/prosiding", "lainnya": "Lainnya"}
_NAMA_TAMPIL = 2


def _ringkas_nama(nama: Sequence[str] | None) -> str:
    """["A", "B", "C", "D"] menjadi "A, B +2"."""
    if not nama:
        return "—"
    sisa = len(nama) - _NAMA_TAMPIL
    return ", ".join(nama[:_NAMA_TAMPIL]) + (f" +{sisa}" if sisa > 0 else "")


def _persen(bagian: int, semua: int) -> str:
    return format_persen(bagian / semua * 100, 1)


@st.cache_data(ttl=LAMA_SIMPAN, show_spinner="Memuat publikasi…")
def ambil_publikasi() -> DataPublikasi:
    baris = kueri(_PUBLIKASI)
    total = len(baris)
    jenis = Counter(b["jenis"] for b in baris)
    jurnal = jenis["jurnal"]
    per_tahun = Counter((b["tahun"], b["jenis"]) for b in baris)
    tertaut = sum(bool(b["dosen"]) for b in baris)
    return DataPublikasi(
        kpi=[
            Kpi("buku", "Jurnal Q1–Q4", format_angka(jurnal), _dari(jurnal, total)),
            Kpi(
                "lampu",
                "Seminar / prosiding",
                format_angka(jenis["seminar"]),
                _dari(jenis["seminar"], total),
            ),
            Kpi(
                "buku",
                "Lainnya",
                format_angka(jenis["lainnya"]),
                "jurnal nasional, buku, dll.",
            ),
            Kpi(
                "dosen",
                "Tertaut ke dosen PENS",
                format_persen(tertaut / total * 100, 0),
                "pemadanan nama penulis",
            ),
        ],
        per_tahun=[
            PublikasiTahunan(tahun, *(per_tahun[tahun, j] for j in _LABEL_JENIS))
            for tahun in sorted({b["tahun"] for b in baris})
        ],
        daftar=[
            Publikasi(
                b["tahun"],
                b["judul"],
                _LABEL_JENIS[b["jenis"]] + (f" ({b['kuartil']})" if b["jenis"] == "jurnal" else ""),
                b["terbitan"] or "—",
                _ringkas_nama(b["dosen"]),
                ", ".join(b["dosen"] or ()),
            )
            for b in baris
        ],
    )


def _dari(bagian: int, semua: int) -> str:
    return f"{_persen(bagian, semua)} dari publikasi"


@st.cache_data(ttl=LAMA_SIMPAN, show_spinner="Memuat HKI…")
def ambil_hki() -> DataHki:
    baris = kueri(_HKI)
    total = len(baris)
    jenis = Counter(b["jenis"] for b in baris)
    paten = jenis["paten"] + jenis["paten sederhana"]
    lainnya = total - paten - jenis["hak cipta"]
    tertaut = sum(bool(b["dosen"]) for b in baris)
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
            Kpi(
                "dosen",
                "Tertaut ke dosen PENS",
                format_persen(tertaut / total * 100, 0),
                "pemadanan nama inventor",
            ),
        ],
        per_kategori=[(_nama_kategori(nama), jumlah) for nama, jumlah in jenis.most_common()],
        daftar=[
            Hki(
                b["tahun"],
                b["judul"],
                _nama_kategori(b["jenis"]),
                b["sumber"],
                _ringkas_nama(b["dosen"]),
                ", ".join(b["dosen"] or ()),
            )
            for b in baris
        ],
    )


def _nama_kategori(jenis: str) -> str:
    return jenis.replace("desain tata letak", "tata letak").capitalize()


def _rentang(awal: int, akhir: int) -> str:
    return str(akhir) if awal == akhir else f"{awal}–{akhir}"


def ambil_research_group() -> DataResearchGroup:
    """Research group yang ada di SK tahun terakhir."""
    baris = kueri(_RESEARCH_GROUP)
    ar9 = ambil_capaian(INSTITUSI, cari_indikator("AR9"))
    terakhir = ar9.deret.historis[-1]
    awal, akhir = min(b["tahun_awal"] for b in baris), baris[0]["tahun_akhir"]
    return DataResearchGroup(
        kpi=[
            Kpi("buku", "Research group", str(len(baris)), f"sesuai SK Direktur {awal}–{akhir}"),
            Kpi(
                "lampu",
                f"AR9 tahun {terakhir.tahun}",
                format_persen(terakhir.nilai),
                "Research group berpublikasi bereputasi",
            ),
            Kpi("buku", "Target AR9", f"{ar9.indikator.target}%", "fase Innovative Polytechnic"),
            Kpi(
                "dosen",
                "Proyeksi 2029",
                format_persen_ringkas(ar9.proyeksi),
                "✓ diproyeksikan tercapai" if ar9.tercapai else "✗ belum tercapai",
            ),
        ],
        capaian_ar9=[(titik.tahun, titik.nilai) for titik in ar9.deret.historis],
        daftar=[
            ResearchGroup(
                nomor,
                b["nama_rg"],
                "Applied Research & Innovation",
                f"SK Direktur RG {_rentang(b['tahun_awal'], akhir)}",
                "Aktif",
            )
            for nomor, b in enumerate(baris, start=1)
        ],
    )
