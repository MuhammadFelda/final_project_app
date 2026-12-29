import psycopg
import pytest
from streamlit.testing.v1 import AppTest
from test_halaman import APP, buka, isi_html

from final_project_app import rute
from final_project_app.basisdata import koneksi
from final_project_app.basisdata.koneksi import kueri
from final_project_app.basisdata.pengaturan import sambungkan
from final_project_app.data.indikator import ambil_capaian
from final_project_app.domain.indikator import DAFTAR_INDIKATOR
from final_project_app.domain.unit import DAFTAR_UNIT, INSTITUSI, cari_unit
from final_project_app.publikasi_hki.data import (
    ambil_data_dasar,
    ambil_hki,
    ambil_periode,
    ambil_publikasi,
    ambil_research_group,
)
from final_project_app.util.format import format_angka


def test_semua_tabel_terisi(jumlah_baris):
    assert all(jumlah_baris.values())
    assert jumlah_baris["indikator"] == 12


def test_tabel_dosen_tidak_memuat_data_pribadi():
    """Repo ini publik, jadi hanya nama dan unit yang boleh disimpan."""
    kolom = kueri("SELECT column_name FROM information_schema.columns WHERE table_name = 'dosen'")
    nama = {baris["column_name"] for baris in kolom}
    assert nama == {"id_dosen", "nama", "id_unit", "id_departemen"}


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


def test_data_dasar_institusi_dan_departemen(jumlah_baris):
    pens, dtik = ambil_data_dasar(INSTITUSI), ambil_data_dasar(cari_unit("DTIK"))
    assert (pens.publikasi, pens.hki) == (jumlah_baris["publikasi"], jumlah_baris["hki"])
    assert 0 < dtik.publikasi < pens.publikasi


def test_daftar_luaran_lengkap(jumlah_baris):
    for nama, data in {
        "publikasi": ambil_publikasi(INSTITUSI),
        "hki": ambil_hki(INSTITUSI),
    }.items():
        jumlah_di_grafik = sum(sum(jenis.values()) for jenis in data.per_tahun.values())
        assert jumlah_di_grafik == len(data.daftar) == jumlah_baris[nama]
    assert len(ambil_research_group().daftar) == ambil_data_dasar(INSTITUSI).research_group


def test_luaran_mengikuti_unit_yang_dipilih():
    dtik = cari_unit("DTIK")
    assert len(ambil_publikasi(dtik).daftar) == ambil_data_dasar(dtik).publikasi
    app = buka(rute.PUBLIKASI_HKI, departemen="DTIK")
    assert f"{format_angka(ambil_data_dasar(dtik).publikasi)} publikasi" in isi_html(app)


@pytest.mark.parametrize("unit", DAFTAR_UNIT, ids=lambda unit: unit.kode)
def test_luaran_bisa_dihitung_untuk_semua_unit(unit):
    for data in (ambil_publikasi(unit), ambil_hki(unit)):
        assert len(data.kpi) == 4
        assert all(list(n) == list(ambil_periode().tahun) for n in data.per_tahun.values())


def test_tabel_dimuat_bertahap_dan_bisa_dicari(jumlah_baris):
    jumlah = format_angka(jumlah_baris["publikasi"])
    app = buka(rute.PUBLIKASI_HKI)
    assert f"Baris 1–50 dari {jumlah}." in isi_html(app)
    app.button(key="tombol-mini-muat-publikasi").click().run()
    assert f"Baris 1–100 dari {jumlah}." in isi_html(app)
    app.text_input(key="cari-luaran").input("tidak-ada-judul-seperti-ini").run()
    assert "0 publikasi</span>" in isi_html(app)


@pytest.mark.parametrize("perintah", ["DROP TABLE pembaruan", "ALTER TABLE pembaruan DROP versi"])
def test_tabel_dibuat_sendiri_bila_belum_ada_atau_versi_lama(perintah):
    with sambungkan() as sambungan:
        sambungan.execute(perintah)
    buka(rute.BERANDA)
    assert len(kueri("SELECT versi FROM pembaruan")) == 1


def test_data_tidak_diisi_ulang_bila_tidak_berubah(monkeypatch):
    def gagal():
        raise AssertionError("tidak perlu diisi ulang")

    monkeypatch.setattr(koneksi, "isi_ulang", gagal)
    buka(rute.BERANDA)


def test_petunjuk_tampil_bila_basis_data_mati(monkeypatch):
    def gagal(*_):
        raise psycopg.OperationalError("connection refused")

    app = AppTest.from_file(str(APP), default_timeout=30).run()
    monkeypatch.setattr(koneksi, "kueri", gagal)
    app.switch_page(rute.BERANDA.berkas).run()
    assert not app.exception
    assert "PostgreSQL tidak bisa dihubungi" in app.error[0].value
