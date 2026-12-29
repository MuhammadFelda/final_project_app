"""Tes bentuk data modul Publikasi & HKI."""

import pytest

from final_project_app.domain.indikator import TAHUN_TARGET, Sumber, indikator_dari_sumber
from final_project_app.domain.unit import KODE_INSTITUSI
from final_project_app.publikasi_hki import data

KODE = [indikator.kode for indikator in indikator_dari_sumber(Sumber.PUBLIKASI_HKI)]


@pytest.mark.parametrize("kode", KODE)
def test_deret_institusi_lengkap_sampai_tahun_target(kode):
    deret = data.ambil_deret()[KODE_INSTITUSI, kode]
    tahun = [titik.tahun for titik in (*deret.historis, *deret.proyeksi)]
    assert tahun == list(range(data.ambil_periode().awal, TAHUN_TARGET + 1))


def test_semua_nilai_dalam_persen():
    for deret in data.ambil_deret().values():
        assert all(0 <= t.nilai <= 100 for t in (*deret.historis, *deret.proyeksi))
        assert all(0 <= t.ci[0] <= t.nilai <= t.ci[1] <= 100 for t in deret.proyeksi)
