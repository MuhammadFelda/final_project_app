"""Pintu data halaman-halaman indikator. Menggabungkan hasil model kedua modul."""

from collections.abc import Sequence

from final_project_app.data import kegiatan as penelitian_pengabdian
from final_project_app.domain.capaian import Capaian, CapaianUnit, Narasi
from final_project_app.domain.indikator import DAFTAR_INDIKATOR, Indikator, Sumber
from final_project_app.domain.narasi import narasi_ar4, narasi_lbe4
from final_project_app.domain.unit import KODE_INSTITUSI, Unit
from final_project_app.publikasi_hki import data as publikasi_hki

_PENYUSUN_NARASI = {"LBE4": narasi_lbe4, "AR4": narasi_ar4}


def ambil_capaian(unit: Unit, indikator: Indikator) -> Capaian:
    if indikator.sumber == Sumber.PENELITIAN_PENGABDIAN:
        deret = penelitian_pengabdian.ambil_deret() if unit.kode == KODE_INSTITUSI else {}
        return Capaian(indikator, deret.get(indikator.kode))
    # AR9 hanya dihitung di tingkat institusi, jadi semua unit memakai angka institusi.
    kode_unit = KODE_INSTITUSI if indikator.hanya_institusi else unit.kode
    return Capaian(indikator, publikasi_hki.ambil_deret().get((kode_unit, indikator.kode)))


def ambil_semua_capaian(unit: Unit) -> list[Capaian]:
    return [ambil_capaian(unit, indikator) for indikator in DAFTAR_INDIKATOR]


def ambil_perbandingan(units: Sequence[Unit], indikator: Indikator) -> list[CapaianUnit]:
    """Capaian satu indikator di beberapa unit, urut dari proyeksi tertinggi."""
    if indikator.hanya_institusi:
        return []
    semua = [
        CapaianUnit(
            unit, ambil_capaian(unit, indikator), publikasi_hki.ambil_data_dasar(unit).dosen_aktif
        )
        for unit in units
    ]
    tersedia = [baris for baris in semua if baris.capaian.tersedia]
    return sorted(tersedia, key=lambda baris: baris.capaian.proyeksi, reverse=True)


def ambil_narasi(unit: Unit, indikator: Indikator) -> Narasi | None:
    """Kalimat khusus, hanya ada untuk sebagian indikator di tingkat institusi."""
    if unit.kode != KODE_INSTITUSI:
        return None
    susun = _PENYUSUN_NARASI.get(indikator.kode)
    return susun(ambil_capaian(unit, indikator)) if susun else None
