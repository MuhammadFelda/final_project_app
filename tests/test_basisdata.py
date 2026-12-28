import psycopg
import pytest
from streamlit.testing.v1 import AppTest
from test_halaman import APP, buka, isi_html

from final_project_app import rute
from final_project_app.basisdata import koneksi
from final_project_app.basisdata.koneksi import kueri
from final_project_app.data.indikator import ambil_capaian, ambil_data_dasar
from final_project_app.data.luaran import ambil_hki, ambil_publikasi, ambil_research_group
from final_project_app.domain.indikator import DAFTAR_INDIKATOR
from final_project_app.domain.unit import DAFTAR_UNIT, INSTITUSI, cari_unit


def test_jumlah_baris_sesuai_dataset(basis_data):
    assert basis_data["publikasi"] == 3644
    assert basis_data["hki"] == 1012
    assert basis_data["penelitian"] == 2084
    assert basis_data["indikator"] == 12


def test_tabel_dosen_tidak_memuat_data_pribadi():
    """Repo ini publik, jadi hanya nama dan unit yang boleh disimpan."""
    kolom = kueri("SELECT column_name FROM information_schema.columns WHERE table_name = 'dosen'")
    assert {baris["column_name"] for baris in kolom} == {"id_dosen", "nama", "id_unit"}


def test_ketercapaian_di_basis_data_sama_dengan_dashboard():
    baris = kueri(
        """
        SELECT unit.kode AS unit, indikator.kode AS indikator, persen_ketercapaian, status
        FROM ketercapaian JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
        WHERE tahun = 2029
        """
    )
    tersimpan = {
        (b["unit"], b["indikator"]): (b["persen_ketercapaian"], b["status"]) for b in baris
    }
    for unit in DAFTAR_UNIT:
        for indikator in DAFTAR_INDIKATOR:
            if (unit.kode, indikator.kode) in tersimpan:
                capaian = ambil_capaian(unit, indikator)
                tingkat, status = tersimpan[unit.kode, indikator.kode]
                assert capaian.status == status
                assert capaian.ketercapaian == pytest.approx(tingkat)


def test_data_dasar_institusi_dan_departemen():
    pens, dtik = ambil_data_dasar(INSTITUSI), ambil_data_dasar(cari_unit("DTIK"))
    assert (pens.publikasi, pens.hki, pens.research_group) == (3644, 1012, 45)
    assert 0 < dtik.publikasi < pens.publikasi


def test_daftar_luaran_lengkap():
    publikasi, hki = ambil_publikasi(), ambil_hki()
    assert sum(t.jurnal + t.seminar + t.lainnya for t in publikasi.per_tahun) == 3644
    assert sum(jumlah for _, jumlah in hki.per_kategori) == len(hki.daftar) == 1012
    assert len(ambil_research_group().daftar) == 45


def test_tabel_dibatasi_dan_bisa_dicari():
    app = buka(rute.PUBLIKASI_HKI)
    assert "Menampilkan 200 dari 3.644 baris" in isi_html(app)
    app.text_input(key="cari-luaran").input("tidak-ada-judul-seperti-ini").run()
    assert "Menampilkan 0 dari 0 baris yang cocok" in isi_html(app)


def test_petunjuk_tampil_bila_basis_data_mati(monkeypatch):
    def gagal(*_):
        raise psycopg.OperationalError("connection refused")

    app = AppTest.from_file(str(APP), default_timeout=30).run()
    monkeypatch.setattr(koneksi, "kueri", gagal)
    app.switch_page(rute.BERANDA.berkas).run()
    assert not app.exception
    assert "PostgreSQL tidak bisa dihubungi" in app.error[0].value
