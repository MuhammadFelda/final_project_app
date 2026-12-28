"""Pintu data halaman-halaman indikator. Nilainya dibaca dari PostgreSQL."""

from collections import defaultdict
from collections.abc import Sequence

import streamlit as st

from final_project_app.basisdata.koneksi import LAMA_SIMPAN, kueri
from final_project_app.data.contoh.indikator import NARASI
from final_project_app.domain.capaian import (
    Capaian,
    CapaianUnit,
    Deret,
    Narasi,
    TitikHistoris,
    TitikProyeksi,
)
from final_project_app.domain.data_dasar import DataDasar
from final_project_app.domain.indikator import DAFTAR_INDIKATOR, Indikator, Sumber
from final_project_app.domain.unit import KODE_INSTITUSI, Unit, unit_anak

_MODEL = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, slope
    FROM model JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
"""
_HISTORIS = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, tahun, nilai, galat_loocv
    FROM nilai_indikator JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    ORDER BY tahun
"""
_PROYEKSI = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, tahun, nilai_proyeksi,
           ci_bawah, ci_atas, pi_bawah, pi_atas
    FROM proyeksi JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    ORDER BY tahun
"""
_DATA_DASAR = """
    WITH milik_unit AS (
        SELECT id_dosen FROM dosen JOIN unit USING (id_unit) WHERE unit.kode = ANY(%(unit)s)
    )
    SELECT
        (SELECT count(DISTINCT id_dosen) FROM dosen_tahunan
         WHERE id_dosen IN (SELECT id_dosen FROM milik_unit)) AS dosen_tercatat,
        (SELECT count(*) FROM publikasi WHERE %(semua)s OR id_publikasi IN
            (SELECT id_publikasi FROM publikasi_dosen JOIN milik_unit USING (id_dosen)))
            AS publikasi,
        (SELECT count(*) FROM hki WHERE %(semua)s OR id_hki IN
            (SELECT id_hki FROM hki_dosen JOIN milik_unit USING (id_dosen))) AS hki,
        (SELECT count(*) FROM penelitian WHERE %(semua)s OR id_penelitian IN
            (SELECT id_penelitian FROM penelitian_dosen JOIN milik_unit USING (id_dosen)))
            AS penelitian,
        (SELECT count(*) FROM research_group
         WHERE tahun = (SELECT max(tahun) FROM research_group)) AS research_group
"""


@st.cache_data(ttl=LAMA_SIMPAN, show_spinner=False)
def _semua_deret() -> dict[tuple[str, str], Deret]:
    """Hasil regresi per pasangan kode unit dan kode indikator."""
    historis, proyeksi = defaultdict(list), defaultdict(list)
    for b in kueri(_HISTORIS):
        titik = TitikHistoris(b["tahun"], b["nilai"], b["galat_loocv"])
        historis[b["unit"], b["indikator"]].append(titik)
    for b in kueri(_PROYEKSI):
        ci, pi = (b["ci_bawah"], b["ci_atas"]), (b["pi_bawah"], b["pi_atas"])
        titik = TitikProyeksi(b["tahun"], b["nilai_proyeksi"], ci, pi)
        proyeksi[b["unit"], b["indikator"]].append(titik)
    return {
        (kunci := (b["unit"], b["indikator"])): Deret(
            b["slope"], tuple(historis[kunci]), tuple(proyeksi[kunci])
        )
        for b in kueri(_MODEL)
    }


def ambil_capaian(unit: Unit, indikator: Indikator) -> Capaian:
    # AR9 hanya dihitung di tingkat institusi, jadi semua unit memakai angka institusi.
    pakai_institusi = indikator.hanya_institusi and indikator.sumber == Sumber.PUBLIKASI_HKI
    kode_unit = KODE_INSTITUSI if pakai_institusi else unit.kode
    return Capaian(indikator, _semua_deret().get((kode_unit, indikator.kode)))


def ambil_semua_capaian(unit: Unit) -> list[Capaian]:
    return [ambil_capaian(unit, indikator) for indikator in DAFTAR_INDIKATOR]


def ambil_perbandingan(units: Sequence[Unit], indikator: Indikator) -> list[CapaianUnit]:
    """Capaian satu indikator di beberapa unit, urut dari proyeksi tertinggi."""
    if indikator.hanya_institusi:
        return []
    semua = [CapaianUnit(unit, ambil_capaian(unit, indikator)) for unit in units]
    tersedia = [baris for baris in semua if baris.capaian.tersedia]
    return sorted(tersedia, key=lambda baris: baris.capaian.proyeksi, reverse=True)


def ambil_data_dasar(unit: Unit) -> DataDasar:
    institusi = unit.kode == KODE_INSTITUSI
    anak = unit_anak(unit.kode)
    if institusi:
        prodi = [prodi for departemen in anak for prodi in unit_anak(departemen.kode)]
    else:
        prodi = anak
    kode = [unit.kode, *(item.kode for item in (*anak, *prodi))]
    # Di tingkat institusi, luaran yang belum tertaut ke dosen ikut dihitung.
    [jumlah] = kueri(_DATA_DASAR, {"unit": kode, "semua": institusi})
    return DataDasar(jumlah_prodi=len(prodi), **jumlah)


def ambil_narasi(unit: Unit, indikator: Indikator) -> Narasi | None:
    """Kalimat khusus, hanya ada untuk sebagian indikator di tingkat institusi."""
    return NARASI.get(indikator.kode) if unit.kode == KODE_INSTITUSI else None
