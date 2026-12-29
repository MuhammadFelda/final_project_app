"""Tes pengambilan keluaran notebook, memakai folder model kecil berisi nama karangan."""

import csv
import shutil
from pathlib import Path

import pytest
from test_halaman import buka, isi_html

from final_project_app import rute
from final_project_app.basisdata import koneksi
from final_project_app.basisdata.isi_data import FOLDER_HASIL, isi_ulang, versi_isi
from final_project_app.basisdata.koneksi import kueri
from final_project_app.publikasi_hki.model.hitung import regresi
from final_project_app.publikasi_hki.model.pemadanan import PemadanNama
from final_project_app.publikasi_hki.model.simpan import simpan
from final_project_app.publikasi_hki.model.sumber import (
    BERKAS,
    KODE_DI_NOTEBOOK,
    HasilModelBermasalahError,
    baca_hasil_model,
)
from final_project_app.publikasi_hki.model.susun import periksa_kecocokan_model, susun_tabel

TAHUN = range(2020, 2026)
NILAI = [10, 14, 18, 22, 26, 30]
"""Naik tepat 4 poin per tahun, jadi proyeksi 2029 adalah 46%."""


def tulis(folder: Path, nama: str, kolom: list[str], baris: list) -> None:
    tujuan = folder / BERKAS[nama][0]
    tujuan.parent.mkdir(parents=True, exist_ok=True)
    with open(tujuan, "w", encoding="utf-8-sig", newline="") as berkas:
        csv.writer(berkas).writerows([kolom, *baris])


@pytest.fixture
def folder_model(tmp_path) -> Path:
    """Folder dengan susunan file yang sama seperti proyek model."""
    folder = tmp_path / "model"
    tulis(
        folder,
        "publikasi",
        ["sumber", "tahun", "judul", "judul_norm", "kuartil", "nama_penulis", "nama_terbitan"],
        [
            ("scopus", 2025, "Jurnal A", "jurnal a", "Q1", "B. Wicaksana", "Journal of A"),
            ("scopus", 2025, "Seminar B", "seminar b", "-", "Citra Lestari", "Proceedings of B"),
            ("google scholar", 2024, "Buku C", "buku c", "-", "Orang Luar", "Penerbit"),
        ],
    )
    tulis(
        folder,
        "hki",
        ["sumber", "tahun", "judul", "judul_norm", "kategori", "inventor"],
        [("sentra", 2025, "Alat", "alat", "paten", "Bagas Wicaksana; Citra Lestari")],
    )
    tulis(
        folder,
        "penelitian",
        ["tahun", "judul", "judul_norm", "ketua", "semua_peneliti_pens"],
        [(2025, "Riset 1", "riset 1", "Citra Lestari", ""), (2025, "Riset 2", "riset 2", "-", "")],
    )
    aktif = [1] * len(TAHUN)
    tulis(
        folder,
        "dosen",
        ["Nama", "NIP", "Departemen", "Program_Studi", *(f"is_dosen_{t}" for t in TAHUN)],
        [
            ("Bagas Wicaksana, S.T.", "111", "Departemen Teknik Elektro", "S2 Keamanan Siber")
            + tuple(aktif),
            ("Citra Lestari, M.T.", "222", "Departemen Teknik Elektro", "D3 Teknik Elektronika")
            + tuple(aktif),
        ],
    )
    tulis(
        folder,
        "tugas_belajar",
        ["Nama", "NIP", "Tahun_Mulai", "Tahun_Selesai", "Kategori_Lokasi"],
        [("Citra Lestari", "222", 2020, 2021, "Luar Negeri")],
    )
    tulis(
        folder,
        "research_group",
        ["tahun_sk", "nama_rg", "anggota_daftar_dosen"],
        [(2025, "Robotika", "Bagas Wicaksana, S.T.")],
    )
    tulis(
        folder,
        "log_pembersihan",
        ["entitas", "aturan", "baris_sebelum", "baris_sesudah"],
        [
            ("publikasi", "Aturan 1: Dedup judul", 9, 3),
            ("hki", "Dedup ketat", 2, 1),
            ("penelitian", "Dedup judul", 4, 2),
        ],
    )
    tulis_model(folder, NILAI)
    return folder


def tulis_model(folder: Path, nilai: list[float]) -> None:
    """Tulis tiga tabel keluaran notebook 02 dan 03 untuk nilai historis yang sama."""
    hasil = regresi(nilai, 4)
    kode = list(KODE_DI_NOTEBOOK.values())
    tulis(
        folder,
        "historis",
        ["tahun", *kode],
        [(t, *[n] * len(kode)) for t, n in zip(TAHUN, nilai, strict=True)],
    )
    tulis(
        folder,
        "parameter",
        list(BERKAS["parameter"][1]),
        [(k, hasil.slope, hasil.intercept, hasil.r2, hasil.mae, hasil.rmse) for k in kode],
    )
    tulis(
        folder,
        "proyeksi",
        list(BERKAS["proyeksi"][1]),
        [(k, 2026 + i, *titik) for k in kode for i, titik in enumerate(hasil.proyeksi)],
    )


@pytest.fixture
def folder_isi(tmp_path, monkeypatch) -> Path:
    """Salinan CSV Publikasi & HKI, yang dibaca dashboard selama tes ini."""
    folder = shutil.copytree(FOLDER_HASIL, tmp_path / "hasil")
    monkeypatch.setattr(koneksi, "versi_isi", lambda: versi_isi(folder))
    monkeypatch.setattr(koneksi, "isi_ulang", lambda: isi_ulang(folder))
    return folder


def isi_folder(folder: Path) -> dict[str, bytes]:
    return {berkas.name: berkas.read_bytes() for berkas in folder.iterdir()}


def perbarui(folder_model: Path, folder_isi: Path) -> None:
    simpan(susun_tabel(baca_hasil_model(folder_model)), folder_isi)


def test_dashboard_mengikuti_hasil_model_terbaru(folder_model, folder_isi):
    perbarui(folder_model, folder_isi)
    detail = {"indikator": "LBE4"}
    html = isi_html(buka(rute.DETAIL, **detail))
    assert "46,0%" in html
    assert "sekitar 46 dari 100 dosen" in html
    assert "3 publikasi, 1 HKI (1 paten, 0 hak cipta), 2 penelitian, 1–2 dosen" in isi_html(
        buka(rute.METODE)
    )

    # Notebook dijalankan ulang dengan hasil lain, tanpa menyalakan ulang dashboard.
    tulis_model(folder_model, [n + 20 for n in NILAI])
    perbarui(folder_model, folder_isi)
    html = isi_html(buka(rute.DETAIL, **detail))
    assert "66,0%" in html
    assert "46,0%" not in html


def test_angka_unit_dihitung_dari_luaran_dosennya(folder_model):
    historis = susun_tabel(baca_hasil_model(folder_model))["nilai_indikator"].baris
    nilai_2025 = {(kode, unit): n for kode, unit, tahun, n, _ in historis if tahun == 2025}
    assert nilai_2025["LBE4", "TE"] == 50
    assert nilai_2025["LBE5", "TE"] == 100
    assert nilai_2025["AR3", "D3TeknikElektronika"] == 100
    assert nilai_2025["AR4", "TE"] == 100
    # Dosen S2 Keamanan Siber ini tercatat di Teknik Elektro, bukan di DTIK.
    assert nilai_2025["LBE4", "S2KeamananSiber"] == 100
    assert nilai_2025["LBE4", "DTIK"] == 0


def test_dosen_tugas_belajar_luar_negeri_tidak_dihitung_aktif(folder_model):
    tabel = susun_tabel(baca_hasil_model(folder_model))
    tahun = [t for id_dosen, t, _ in tabel["dosen_tahunan"].baris if id_dosen == 2]
    assert tahun == [2022, 2023, 2024, 2025]


def test_data_pribadi_tidak_ikut_disimpan(folder_model):
    tabel = susun_tabel(baca_hasil_model(folder_model))
    assert not any({"111", "222"} & set(map(str, b)) for t in tabel.values() for b in t.baris)


def rusak_kolom(folder):
    letak = folder / BERKAS["parameter"][0]
    letak.write_text(letak.read_text("utf-8-sig").replace("R_squared", "R2"), "utf-8")


def rusak_berkas_hilang(folder):
    (folder / BERKAS["proyeksi"][0]).unlink()


def rusak_belum_selesai(folder):
    letak = folder / BERKAS["publikasi"][0]
    baris = letak.read_text("utf-8-sig").splitlines()
    letak.write_text("\n".join(baris[:-1]), "utf-8")


def rusak_nilai_kosong(folder):
    letak = folder / BERKAS["historis"][0]
    letak.write_text(letak.read_text("utf-8-sig").replace("2025,30,", "2025,,"), "utf-8")


def rusak_tahun_proyeksi(folder):
    letak = folder / BERKAS["proyeksi"][0]
    baris = [b for b in letak.read_text("utf-8-sig").splitlines() if "LBE4,2029" not in b]
    letak.write_text("\n".join(baris), "utf-8")


@pytest.mark.parametrize(
    ("rusak", "pesan"),
    [
        (rusak_kolom, "tidak punya kolom R_squared"),
        (rusak_berkas_hilang, "proyeksi_lengkap_detail_2026_2029.csv tidak ada"),
        (rusak_belum_selesai, "notebook 01 belum selesai"),
        (rusak_nilai_kosong, "berisi nilai kosong"),
        (rusak_tahun_proyeksi, "LBE4 harus berisi tahun 2026 sampai 2029"),
        (shutil.rmtree, "tidak ditemukan"),
    ],
)
def test_keluaran_bermasalah_tidak_menyentuh_data_lama(folder_model, folder_isi, rusak, pesan):
    semula = isi_folder(folder_isi)
    [sebelum] = kueri("SELECT versi FROM pembaruan")
    rusak(folder_model)
    with pytest.raises(HasilModelBermasalahError, match=pesan):
        perbarui(folder_model, folder_isi)
    assert isi_folder(folder_isi) == semula
    assert kueri("SELECT versi FROM pembaruan") == [sebelum]


def test_gagal_mengisi_basis_data_tidak_mengubah_data_lama(folder_model, folder_isi):
    semula = isi_folder(folder_isi)
    [sebelum] = kueri("SELECT versi FROM pembaruan")
    tabel = susun_tabel(baca_hasil_model(folder_model))
    tabel["hki_dosen"].baris.append((999, 999))
    with pytest.raises(Exception, match="foreign key"):
        simpan(tabel, folder_isi)
    assert isi_folder(folder_isi) == semula
    assert kueri("SELECT versi FROM pembaruan") == [sebelum]


def test_model_selain_regresi_linear_diberi_peringatan(folder_model):
    assert periksa_kecocokan_model(baca_hasil_model(folder_model)) == []
    letak = folder_model / BERKAS["parameter"][0]
    baris = letak.read_text("utf-8-sig").splitlines()
    baris[1] = "LBE4,7.5,10,1,0,0"
    letak.write_text("\n".join(baris), "utf-8")
    assert periksa_kecocokan_model(baca_hasil_model(folder_model)) == ["LBE4"]


@pytest.mark.parametrize(
    ("tertulis", "hasil"),
    [
        ("Bagas Wicaksana", {1}),
        ("B. Wicaksana", {1}),
        ("Bagas Wicaksanna", {1}),
        ("Citra Lestari and Bagas Wicaksana", {1, 2}),
        ("Wicaksana", set()),
        ("Orang Lain", set()),
        ("", set()),
    ],
)
def test_pemadanan_nama(tertulis, hasil):
    pemadan = PemadanNama([(1, "Bagas Wicaksana, S.T."), (2, "Dr. Citra Lestari, M.T.")])
    assert pemadan.cari(tertulis) == hasil
