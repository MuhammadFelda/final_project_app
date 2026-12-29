"""Tes bentuk data modul Penelitian & Pengabdian. Tetap berlaku setelah data contohnya diganti."""

from dataclasses import replace

import pytest
from test_halaman import buka, isi_html

from final_project_app import rute
from final_project_app.domain.indikator import TAHUN_TARGET, Sumber, indikator_dari_sumber
from final_project_app.domain.kegiatan import PENELITIAN, PENGABDIAN, Kegiatan

data = pytest.importorskip("final_project_app.penelitian_pengabdian.data")

KODE = [indikator.kode for indikator in indikator_dari_sumber(Sumber.PENELITIAN_PENGABDIAN)]


@pytest.mark.parametrize("kode", KODE)
def test_deret_lengkap_sampai_tahun_target(kode):
    deret = data.ambil_deret()[kode]
    titik = [*deret.historis, *deret.proyeksi]
    assert len(deret.historis) >= 2
    assert deret.proyeksi
    assert [t.tahun for t in titik] == list(range(titik[0].tahun, TAHUN_TARGET + 1))
    assert all(0 <= t.nilai <= 100 for t in titik)
    assert all(t.ci[0] <= t.nilai <= t.ci[1] for t in deret.proyeksi)


def test_kegiatan_sesuai_bentuk_yang_dibutuhkan_halaman():
    kegiatan = data.ambil_kegiatan()
    assert [t.tahun for t in kegiatan.per_tahun] == list(kegiatan.periode.tahun)
    assert {k.jenis for k in kegiatan.daftar} <= {PENELITIAN, PENGABDIAN}
    assert kegiatan.ketua_belum_tertaut <= kegiatan.total


def test_daftar_kegiatan_panjang_dimuat_bertahap(monkeypatch):
    daftar = [Kegiatan(2025, "Robot sawah", PENELITIAN, "Dasar", "Amang Sudarsono")] * 120
    panjang = replace(data.ambil_kegiatan(), daftar=daftar)
    monkeypatch.setattr(data, "ambil_kegiatan", lambda: panjang)
    app = buka(rute.KEGIATAN)
    assert "Baris 1–50 dari" in isi_html(app)
    app.button(key="tombol-mini-muat-kegiatan").click().run()
    assert "Baris 1–100 dari" in isi_html(app)
