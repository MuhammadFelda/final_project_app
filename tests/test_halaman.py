"""Membuka setiap halaman seperti pengguna, tanpa browser."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from final_project_app import rute

APP = Path(__file__).parent.parent / "app.py"


def buka(tujuan: rute.Rute, **alamat: str) -> AppTest:
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    for kunci, nilai in alamat.items():
        app.query_params[kunci] = nilai
    app.switch_page(tujuan.berkas).run()
    assert not app.exception
    return app


def isi_html(app: AppTest) -> str:
    return " ".join(elemen.proto.body for elemen in app.main.get("html"))


@pytest.mark.parametrize("tujuan", rute.SEMUA_RUTE, ids=lambda item: item.alamat)
def test_semua_halaman_terbuka(tujuan):
    assert isi_html(buka(tujuan))


@pytest.mark.parametrize(
    ("tujuan", "bagian"),
    [
        (rute.PUBLIKASI_HKI, "HKI"),
        (rute.METODE, "Data bersama"),
        (rute.KELOLA_DATA, "Dosen & prodi"),
        (rute.KELOLA_DATA, "Skema & penanda"),
        (rute.KELOLA_DATA, "Dokumen SK"),
    ],
)
def test_tab_terbuka_dari_alamat(tujuan, bagian):
    buka(tujuan, bagian=bagian)


def test_tombol_masuk_membuka_beranda():
    app = AppTest.from_file(str(APP), default_timeout=30).run()
    app.button[0].click().run()
    assert not app.exception
    assert "Dari kegiatan, ke luaran, ke capaian" in isi_html(app)


def test_unit_dari_alamat_dipakai_di_halaman_indikator():
    app = buka(rute.INDIKATOR, departemen="DTIK")
    assert app.selectbox(key="pilih-departemen").value == "DTIK"
    assert "DTIK (departemen)" in isi_html(app).replace("(DEPARTEMEN)", "(departemen)")


def test_ganti_departemen_menghapus_prodi():
    app = buka(rute.INDIKATOR, departemen="DTIK", prodi="STrTeknikInformatika")
    app.selectbox(key="pilih-departemen").select("TE").run()
    assert not app.exception
    assert app.query_params["departemen"] == "TE"
    assert "prodi" not in app.query_params


@pytest.mark.parametrize("kode", ["LBE4", "AR4", "AR9", "AR10"])
def test_detail_setiap_jenis_indikator(kode):
    assert kode in isi_html(buka(rute.DETAIL, indikator=kode))


def test_alamat_salah_kembali_ke_pilihan_bawaan():
    app = buka(rute.DETAIL, indikator="TIDAK-ADA", departemen="TIDAK-ADA")
    assert app.selectbox(key="pilih-indikator").value == "LBE4"
