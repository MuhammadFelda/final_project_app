"""Membuka setiap halaman seperti pengguna, tanpa browser."""

import json
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from final_project_app import rute
from final_project_app.data.beranda import ambil_beranda
from final_project_app.domain.indikator import DAFTAR_INDIKATOR, Sumber, indikator_dari_sumber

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
    html = isi_html(buka(tujuan))
    assert html
    # Nama warna yang salah membuat keterangan grafik kosong tanpa pesan kesalahan.
    assert all(w.startswith(("#", "rgb")) for w in re.findall(r"background:([^\"]+)\"", html))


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


@pytest.mark.parametrize("sumber", Sumber)
def test_beranda_menampilkan_proyeksi_enam_indikator_setiap_modul(sumber):
    beranda = isi_html(buka(rute.BERANDA, sumber=sumber))
    assert "Proyeksi indikator RIPI menuju target 2029" in beranda
    tampil = {i.kode for i in DAFTAR_INDIKATOR if f">{i.kode}</b>" in beranda}
    assert tampil == {indikator.kode for indikator in indikator_dari_sumber(sumber)}


def test_titik_grafik_beranda_sama_dengan_data_dan_proyeksi():
    """Garisnya boleh melengkung, titiknya tidak boleh bergeser."""
    app = buka(rute.BERANDA)
    figur = json.loads(app.get("plotly_chart")[0].proto.spec)
    titik = {
        jejak["name"]: list(zip(jejak["x"], jejak["y"], strict=True))
        for jejak in figur["data"]
        if jejak["mode"] == "markers"
    }
    for capaian in ambil_beranda().capaian[Sumber.PUBLIKASI_HKI]:
        deret = capaian.deret
        assert titik[capaian.indikator.kode] == [
            (isi.tahun, isi.nilai) for isi in (*deret.historis, *deret.proyeksi)
        ]


def test_rentang_keyakinan_tampil_saat_indikator_disorot():
    app = buka(rute.BERANDA)
    assert "rentang keyakinan 95%" not in isi_html(app)
    app.button(key="lapis-proyeksi-LBE4").click().run()
    assert "rentang keyakinan 95% LBE4" in isi_html(app)
    app.button(key="lapis-proyeksi-LBE4").click().run()
    assert "rentang keyakinan 95%" not in isi_html(app)


@pytest.mark.parametrize("sumber", Sumber)
def test_tautan_beranda_membuka_indikator_dari_satu_sumber(sumber):
    app = buka(rute.INDIKATOR, sumber=sumber)
    assert app.segmented_control(key="saring-sumber").value == sumber
    kartu = isi_html(app)
    tampil = {i.kode for i in DAFTAR_INDIKATOR if f">{i.kode}</span>" in kartu}
    assert tampil == {indikator.kode for indikator in indikator_dari_sumber(sumber)}
    assert (
        f"dari {len(tampil)} indikator {sumber.replace('&', '&amp;')} diproyeksikan tercapai"
        in kartu
    )


def test_ringkasan_indikator_mengikuti_sumber_semua():
    html = isi_html(buka(rute.INDIKATOR))
    assert f"dari {len(DAFTAR_INDIKATOR)} indikator RIPI diproyeksikan tercapai" in html


def test_perbandingan_memakai_satu_garis_target():
    app = buka(rute.PERBANDINGAN, tingkat="Program studi", induk="DTIK")
    assert isi_html(app).count("Target 50%</b>") == 1


@pytest.mark.parametrize(
    ("tujuan", "alamat", "judul"),
    [
        (rute.KEGIATAN, {}, "Daftar kegiatan"),
        (rute.KEGIATAN, {"bagian": "Penelitian"}, "Daftar penelitian"),
        (rute.KEGIATAN, {"bagian": "Pengabdian"}, "Daftar pengabdian"),
        (rute.PUBLIKASI_HKI, {}, "Daftar publikasi"),
        (rute.PUBLIKASI_HKI, {"bagian": "HKI"}, "Daftar HKI"),
        (rute.PUBLIKASI_HKI, {"bagian": "Research group"}, "Daftar research group"),
    ],
)
def test_kerangka_kegiatan_dan_luaran_sama(tujuan, alamat, judul):
    html = isi_html(buka(tujuan, **alamat))
    assert html.count('class="kpi"') == 4
    assert html.index('class="kpi"') < html.index("per tahun") < html.index(judul)


def test_alamat_salah_kembali_ke_pilihan_bawaan():
    app = buka(rute.DETAIL, indikator="TIDAK-ADA", departemen="TIDAK-ADA")
    assert app.selectbox(key="pilih-indikator").value == "LBE4"


def test_menu_tetap_ciut_saat_pindah_halaman():
    app = buka(rute.BERANDA)
    assert app.button(key="lebar-menu").label == "Ciutkan menu"
    app.button(key="lebar-menu").click().run()
    app.switch_page(rute.KEGIATAN.berkas).run()
    assert not app.exception
    assert app.button(key="lebar-menu").label == "Lebarkan menu"
