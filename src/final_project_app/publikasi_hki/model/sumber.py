"""Membaca dan memeriksa keluaran notebook sebelum dipakai.

Semua masalah dikumpulkan dulu, supaya bisa diperbaiki sekaligus.
"""

import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from final_project_app.domain.indikator import TAHUN_TARGET
from final_project_app.domain.unit import DAFTAR_UNIT, KODE_INSTITUSI

KODE_DI_NOTEBOOK = {
    "LBE4": "LBE4",
    "LBE5": "LBE5",
    "AR2": "AR2",
    "AR3": "AR3",
    "AR4": "AR4 (Paten+HakCipta)",
    "AR9": "AR9",
}
"""Kode indikator di dashboard dan namanya di tabel keluaran notebook."""

KODE_DEPARTEMEN = {
    "Departemen Teknik Elektro": "TE",
    "Departemen Teknik Informatika dan Komputer": "DTIK",
    "Departemen Teknik Mekanika dan Energi": "TME",
    "Departemen Teknologi Multimedia Kreatif": "TMK",
}

KOLOM_PARAMETER = {
    "slope_b (Laju/Tahun)": "slope",
    "intercept_a (Baseline 2020)": "intercept",
    "R_squared": "r2",
    "LOOCV_MAE (% poin)": "mae",
    "LOOCV_RMSE (% poin)": "rmse",
}
KOLOM_PROYEKSI = ("nilai_proyeksi", "ci_95_low", "ci_95_high", "pi_95_low", "pi_95_high")
BERKAS = {
    "publikasi": (
        "data/processed/publikasi_bersih.csv",
        ("sumber", "tahun", "judul", "judul_norm", "kuartil", "nama_penulis", "nama_terbitan"),
    ),
    "hki": (
        "data/processed/hki_bersih.csv",
        ("sumber", "tahun", "judul", "judul_norm", "kategori", "inventor"),
    ),
    "penelitian": (
        "data/processed/penelitian_bersih.csv",
        ("tahun", "judul", "judul_norm", "ketua", "semua_peneliti_pens"),
    ),
    "dosen": ("data/reference/daftar_dosen.csv", ("Nama", "NIP", "Departemen", "Program_Studi")),
    "tugas_belajar": (
        "data/reference/data_tubel_lengkap.csv",
        ("Nama", "NIP", "Tahun_Mulai", "Tahun_Selesai", "Kategori_Lokasi"),
    ),
    "research_group": (
        "data/reference/research_group_members_official.csv",
        ("tahun_sk", "nama_rg", "anggota_daftar_dosen"),
    ),
    "log_pembersihan": (
        "outputs/tables/log_pembersihan.csv",
        ("entitas", "aturan", "baris_sebelum", "baris_sesudah"),
    ),
    "historis": (
        "outputs/tables/nilai_indikator_historis.csv",
        ("tahun", *KODE_DI_NOTEBOOK.values()),
    ),
    "parameter": (
        "outputs/tables/parameter_regresi_dan_loocv.csv",
        ("kode_indikator", *KOLOM_PARAMETER),
    ),
    "proyeksi": (
        "outputs/tables/proyeksi_lengkap_detail_2026_2029.csv",
        ("kode_indikator", "tahun", *KOLOM_PROYEKSI),
    ),
}
"""Letak tiap file di folder proyek model, dan kolom yang dipakai dashboard."""

LUARAN = ("publikasi", "hki", "penelitian")
KELUARAN_MODEL = ("historis", "parameter", "proyeksi")
JUMLAH_TAHUN = range(4, 15)
"""Batas banyaknya tahun historis yang didukung perhitungan rentang keyakinan."""


class HasilModelBermasalahError(Exception):
    """Keluaran notebook belum lengkap atau bentuknya berubah."""

    def __init__(self, masalah: list[str]) -> None:
        super().__init__("\n".join(f"- {isi}" for isi in masalah))


@dataclass(frozen=True)
class HasilModel:
    """Isi semua file yang sudah diperiksa."""

    tabel: dict[str, pd.DataFrame]
    tahun: tuple[int, ...]
    """Tahun historis, berurutan."""
    tahun_proyeksi: tuple[int, ...]
    tanggal: date
    """Tanggal notebook terakhir menulis hasil model."""


def kode_unit(program_studi: str | float) -> str:
    """ "D3 Teknik Informatika" menjadi "D3TeknikInformatika". Tanpa prodi masuk ke PENS."""
    if pd.isna(program_studi):
        return KODE_INSTITUSI
    return re.sub(r"[^A-Za-z0-9]", "", program_studi)


def baca_hasil_model(folder: Path) -> HasilModel:
    tabel = _baca_tabel(folder)
    tahun = _periksa_historis(tabel["historis"])
    tahun_proyeksi = tuple(range(tahun[-1] + 1, TAHUN_TARGET + 1))
    masalah = [
        *_periksa_parameter(tabel["parameter"]),
        *_periksa_proyeksi(tabel["proyeksi"], tahun_proyeksi),
        *_periksa_dosen(tabel["dosen"], tahun),
        *_periksa_luaran(tabel, tahun),
        *_periksa_angka(tabel["tugas_belajar"], "tugas_belajar", ["Tahun_Mulai", "Tahun_Selesai"]),
        *_periksa_angka(tabel["research_group"], "research_group", ["tahun_sk"]),
    ]
    if masalah:
        raise HasilModelBermasalahError(masalah)
    waktu = max(_waktu_ubah(folder, nama) for nama in KELUARAN_MODEL)
    return HasilModel(tabel, tahun, tahun_proyeksi, datetime.fromtimestamp(waktu).date())


def periksa_urutan_jalan(folder: Path) -> str | None:
    """Peringatan bila data bersih lebih baru daripada hasil modelnya."""
    data = max(_waktu_ubah(folder, nama) for nama in LUARAN)
    model = min(_waktu_ubah(folder, nama) for nama in KELUARAN_MODEL)
    if data <= model:
        return None
    return (
        "Data bersih lebih baru daripada hasil modelnya. Bila notebook 02 dan 03 belum dijalankan "
        "setelah notebook 01, jalankan dulu lalu ulangi perintah ini."
    )


def _letak(nama: str) -> str:
    return BERKAS[nama][0]


def _waktu_ubah(folder: Path, nama: str) -> float:
    return (folder / _letak(nama)).stat().st_mtime


def _baca_tabel(folder: Path) -> dict[str, pd.DataFrame]:
    if not folder.is_dir():
        raise HasilModelBermasalahError([f"Folder {folder} tidak ditemukan."])
    tabel, masalah = {}, []
    for nama, (letak, kolom) in BERKAS.items():
        try:
            isi = pd.read_csv(folder / letak, dtype={"NIP": str}, encoding="utf-8-sig")
        except FileNotFoundError:
            masalah.append(f"{letak} tidak ada.")
            continue
        except (OSError, UnicodeDecodeError, pd.errors.EmptyDataError, pd.errors.ParserError) as e:
            masalah.append(f"{letak} tidak bisa dibaca: {e}")
            continue
        hilang = [k for k in kolom if k not in isi.columns]
        if hilang:
            masalah.append(f"{letak} tidak punya kolom {', '.join(hilang)}.")
        elif isi.empty:
            masalah.append(f"{letak} tidak punya baris data.")
        tabel[nama] = isi
    if masalah:
        raise HasilModelBermasalahError(masalah)
    return tabel


def _periksa_angka(isi: pd.DataFrame, nama: str, kolom: list[str]) -> list[str]:
    return [
        f"{_letak(nama)} kolom {k} berisi nilai kosong atau bukan angka."
        for k in kolom
        if pd.to_numeric(isi[k], errors="coerce").isna().any()
    ]


def _periksa_historis(isi: pd.DataFrame) -> tuple[int, ...]:
    """Tahun historis. Pemeriksaan lain membutuhkannya, jadi masalah di sini langsung dilaporkan."""
    letak, kode = _letak("historis"), list(KODE_DI_NOTEBOOK.values())
    if masalah := _periksa_angka(isi, "historis", ["tahun", *kode]):
        raise HasilModelBermasalahError(masalah)
    tahun = tuple(int(t) for t in isi["tahun"])
    if tahun != tuple(range(tahun[0], tahun[0] + len(tahun))):
        masalah.append(f"{letak} tahunnya tidak berurutan atau ada yang terlewat.")
    if len(tahun) not in JUMLAH_TAHUN:
        masalah.append(
            f"{letak} berisi {len(tahun)} tahun. Yang didukung {JUMLAH_TAHUN[0]} sampai "
            f"{JUMLAH_TAHUN[-1]} tahun."
        )
    if tahun[-1] >= TAHUN_TARGET:
        masalah.append(f"{letak} sudah sampai {tahun[-1]}, tidak ada tahun yang diproyeksikan.")
    if not isi[kode].apply(lambda kolom: kolom.between(0, 100)).all(axis=None):
        masalah.append(f"{letak} berisi nilai di luar 0–100%.")
    if masalah:
        raise HasilModelBermasalahError(masalah)
    return tahun


def _periksa_parameter(isi: pd.DataFrame) -> list[str]:
    letak = _letak("parameter")
    masalah = [
        f"{letak} harus punya tepat satu baris untuk {kode}."
        for kode in KODE_DI_NOTEBOOK.values()
        if (isi["kode_indikator"] == kode).sum() != 1
    ]
    return masalah + _periksa_angka(isi, "parameter", list(KOLOM_PARAMETER))


def _periksa_proyeksi(isi: pd.DataFrame, tahun_proyeksi: tuple[int, ...]) -> list[str]:
    letak = _letak("proyeksi")
    if masalah := _periksa_angka(isi, "proyeksi", ["tahun", *KOLOM_PROYEKSI]):
        return masalah
    for kode in KODE_DI_NOTEBOOK.values():
        tahun = tuple(sorted(int(t) for t in isi.loc[isi["kode_indikator"] == kode, "tahun"]))
        if tahun != tahun_proyeksi:
            masalah.append(
                f"{letak} untuk {kode} harus berisi tahun {tahun_proyeksi[0]} sampai "
                f"{tahun_proyeksi[-1]}, masing-masing satu baris."
            )
    urutan = isi[["pi_95_low", "ci_95_low", "nilai_proyeksi", "ci_95_high", "pi_95_high"]]
    if (urutan.diff(axis=1) < 0).any(axis=None):
        masalah.append(f"{letak} berisi proyeksi yang berada di luar rentang 95%-nya.")
    if not urutan.apply(lambda kolom: kolom.between(0, 100)).all(axis=None):
        masalah.append(f"{letak} berisi nilai di luar 0–100%.")
    return masalah


def _periksa_dosen(isi: pd.DataFrame, tahun: tuple[int, ...]) -> list[str]:
    letak = _letak("dosen")
    hilang = [f"is_dosen_{t}" for t in tahun if f"is_dosen_{t}" not in isi.columns]
    if hilang:
        return [f"{letak} tidak punya kolom {', '.join(hilang)}."]
    dikenal = {unit.kode for unit in DAFTAR_UNIT}
    prodi, departemen = set(isi["Program_Studi"].dropna()), set(isi["Departemen"].dropna())
    asing = sorted(p for p in prodi if kode_unit(p) not in dikenal)
    asing += sorted(departemen - KODE_DEPARTEMEN.keys())
    if asing:
        return [f"{letak} memuat unit yang belum dikenal dashboard: {', '.join(asing)}."]
    if isi["Nama"].isna().any():
        return [f"{letak} berisi nama kosong."]
    return _periksa_angka(isi, "dosen", [f"is_dosen_{t}" for t in tahun])


def _periksa_luaran(tabel: dict[str, pd.DataFrame], tahun: tuple[int, ...]) -> list[str]:
    masalah = []
    log = tabel["log_pembersihan"]
    if salah := _periksa_angka(log, "log_pembersihan", ["baris_sebelum", "baris_sesudah"]):
        return salah
    for nama in LUARAN:
        isi = tabel[nama]
        if salah := _periksa_angka(isi, nama, ["tahun"]):
            masalah += salah
            continue
        if not isi["tahun"].isin(tahun).all():
            masalah.append(
                f"{_letak(nama)} berisi tahun di luar {tahun[0]}–{tahun[-1]}, sedangkan nilai "
                "indikator hanya sampai rentang itu. Jalankan lagi notebook 02 dan 03."
            )
        if isi["judul"].isna().any():
            masalah.append(f"{_letak(nama)} berisi judul kosong.")
        sisa = log.loc[log["entitas"] == nama, "baris_sesudah"]
        if sisa.empty or int(sisa.iloc[-1]) != len(isi):
            tercatat = "tidak ada" if sisa.empty else int(sisa.iloc[-1])
            masalah.append(
                f"{_letak(nama)} berisi {len(isi)} baris, tetapi catatan di "
                f"{_letak('log_pembersihan')} {tercatat}. Kemungkinan notebook 01 belum selesai."
            )
    return masalah
