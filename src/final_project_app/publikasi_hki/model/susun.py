"""Menyusun isi tabel basis data dari keluaran notebook.

Data pribadi dosen seperti NIP hanya dipakai saat mencocokkan dan tidak ikut disimpan.
"""

import html
import re
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

import pandas as pd

from final_project_app.domain.unit import DAFTAR_UNIT, KODE_INSTITUSI
from final_project_app.publikasi_hki.model.hitung import (
    DataUnit,
    Luaran,
    Regresi,
    galat_loocv,
    nilai_unit,
    regresi,
)
from final_project_app.publikasi_hki.model.pemadanan import GELAR, PemadanNama, kata_nama
from final_project_app.publikasi_hki.model.sumber import (
    KODE_DEPARTEMEN,
    KODE_DI_NOTEBOOK,
    KOLOM_PARAMETER,
    KOLOM_PROYEKSI,
    HasilModel,
    kode_unit,
)

KUARTIL = ("Q1", "Q2", "Q3", "Q4")
SUMBER_BEREPUTASI = ("scopus", "ieee xplore (ies)", "sinta harvested")
POLA_SEMINAR = re.compile(
    r"conference|proceeding|symposium|seminar|workshop|colloquium|congress", re.IGNORECASE
)
POLA_JURNAL = re.compile(
    r"\b(journal|transactions|letters|magazine|review|communications in)\b", re.IGNORECASE
)
LABEL_LOG = {"publikasi": "Publikasi", "hki": "HKI", "penelitian": "Penelitian"}
TOLERANSI_SLOPE = 0.02
"""Selisih wajar karena angka di keluaran notebook sudah dibulatkan."""


@dataclass(frozen=True)
class Tabel:
    kolom: tuple[str, ...]
    baris: list[tuple]


def susun_tabel(hasil: HasilModel) -> dict[str, Tabel]:
    """Isi setiap tabel yang berasal dari notebook, menurut nama tabelnya."""
    dosen = hasil.tabel["dosen"]
    pemadan = PemadanNama(dosen["Nama"].items())
    publikasi = _publikasi(hasil.tabel["publikasi"], pemadan)
    hki = _hki(hasil.tabel["hki"], pemadan)
    penelitian = _penelitian(hasil.tabel["penelitian"], pemadan)
    research_group = _research_group(hasil.tabel["research_group"], dosen)
    aktif = {tahun: _dosen_aktif(hasil, tahun) for tahun in hasil.tahun}

    dipakai = set().union(
        *aktif.values(),
        *(df["dosen"].explode().dropna() for df in (publikasi, hki, penelitian, research_group)),
    )
    urut = sorted(dipakai, key=lambda i: dosen["Nama"][i])
    id_dosen = {i: nomor for nomor, i in enumerate(urut, start=1)}
    prodi = {i: kode_unit(dosen["Program_Studi"][i]) for i in urut}
    departemen = {i: KODE_DEPARTEMEN.get(dosen["Departemen"][i], "") for i in urut}

    luaran = [_daftar_luaran(isi) for isi in (publikasi, hki, penelitian)]

    def data_unit(kode: str) -> DataUnit:
        anggota = frozenset(i for i in urut if kode in (prodi[i], departemen[i]))
        return DataUnit(*luaran, anggota, {t: isi & anggota for t, isi in aktif.items()})

    return {
        "dosen": Tabel(
            ("id_dosen", "nama", "kode_unit", "kode_departemen"),
            [(id_dosen[i], rapikan(dosen["Nama"][i]), prodi[i], departemen[i]) for i in urut],
        ),
        "dosen_tahunan": Tabel(
            ("id_dosen", "tahun", "kode_unit"),
            [(id_dosen[i], t, prodi[i]) for i in urut for t in hasil.tahun if i in aktif[t]],
        ),
        **_tabel_luaran("publikasi", publikasi, ["jenis", "kuartil", "terbitan"], id_dosen),
        **_tabel_luaran("hki", hki, ["jenis", "sumber"], id_dosen),
        **_tabel_luaran("penelitian", penelitian, [], id_dosen),
        **_tabel_research_group(research_group, id_dosen),
        "log_pembersihan": _log_pembersihan(hasil.tabel["log_pembersihan"]),
        "pembaruan": Tabel(("tanggal_data",), [(hasil.tanggal.isoformat(),)]),
        **_tabel_model(hasil, data_unit),
    }


def periksa_kecocokan_model(hasil: HasilModel) -> list[str]:
    """Kode indikator yang modelnya di notebook tampaknya bukan lagi regresi linear biasa."""
    parameter = hasil.tabel["parameter"].set_index("kode_indikator")
    return [
        kode
        for kode, nama in KODE_DI_NOTEBOOK.items()
        if abs(
            regresi(hasil.tabel["historis"][nama], 1).slope
            - parameter.loc[nama, "slope_b (Laju/Tahun)"]
        )
        > TOLERANSI_SLOPE
    ]


def rapikan(teks: Any) -> str:
    """Kode HTML dan spasi berlebih dihapus."""
    return "" if pd.isna(teks) else re.sub(r"\s+", " ", html.unescape(str(teks))).strip()


# Dosen aktif


def _dosen_aktif(hasil: HasilModel, tahun: int) -> frozenset[int]:
    """Dosen tetap yang tidak sedang tugas belajar di luar negeri pada tahun itu."""
    dosen, tubel = hasil.tabel["dosen"], hasil.tabel["tugas_belajar"]
    lokasi = tubel["Kategori_Lokasi"].astype(str)
    berjalan = tubel[
        lokasi.str.contains("Luar Negeri", case=False)
        & (tubel["Tahun_Mulai"] <= tahun)
        & (tubel["Tahun_Selesai"] >= tahun)
    ]
    nip = {_nip(n) for n in berjalan["NIP"]} - {""}
    nama = [kata for n in berjalan["Nama"] if (kata := _kata_utama(n))]
    return frozenset(
        i
        for i in dosen.index[dosen[f"is_dosen_{tahun}"] == 1]
        if _nip(dosen["NIP"][i]) not in nip
        and not any(kata <= _kata_utama(dosen["Nama"][i]) for kata in nama)
    )


def _nip(nilai: Any) -> str:
    return "" if pd.isna(nilai) else str(nilai).strip().removesuffix(".0")


def _kata_utama(nama: str) -> set[str]:
    return {kata for kata in kata_nama(nama) if len(kata) > 1 and kata not in GELAR}


# Luaran


def _publikasi(isi: pd.DataFrame, pemadan: PemadanNama) -> pd.DataFrame:
    # Google Scholar menulis nama penulis lebih lengkap, jadi dipakai lebih dulu bila ada.
    scholar = isi[isi["sumber"] == "google scholar"].dropna(subset="nama_penulis")
    penulis_scholar = scholar.groupby("judul_norm")["nama_penulis"].first()
    penulis = isi["judul_norm"].map(penulis_scholar).fillna(isi["nama_penulis"])
    return _urutkan(
        isi.assign(
            jenis=[
                _jenis_publikasi(*baris)
                for baris in zip(isi["sumber"], isi["nama_terbitan"], isi["kuartil"], strict=True)
            ],
            kuartil=isi["kuartil"].where(isi["kuartil"].isin(KUARTIL), ""),
            terbitan=isi["nama_terbitan"].map(_nama_terbitan),
            dosen=penulis.map(pemadan.cari),
        )
    )


def _jenis_publikasi(sumber: Any, terbitan: Any, kuartil: Any) -> str:
    """Seminar bila terbitannya prosiding bereputasi, jurnal bila punya kuartil Q1–Q4."""
    if _adalah_seminar(str(sumber).strip().lower(), str(terbitan), str(kuartil).strip().upper()):
        return "seminar"
    return "jurnal" if kuartil in KUARTIL else "lainnya"


def _adalah_seminar(sumber: str, terbitan: str, kuartil: str) -> bool:
    if sumber not in SUMBER_BEREPUTASI:
        return False
    if sumber == "ieee xplore (ies)" or POLA_SEMINAR.search(terbitan):
        return True
    return kuartil in ("-", "", "NAN") and not POLA_JURNAL.search(terbitan)


def _nama_terbitan(teks: Any) -> str:
    """Alamat web yang ikut terambil dari Google Scholar dibuang."""
    return re.sub(r"\(?https?://\S+", "", rapikan(teks)).strip(" ,…")


def _hki(isi: pd.DataFrame, pemadan: PemadanNama) -> pd.DataFrame:
    return _urutkan(
        isi.assign(
            jenis=isi["kategori"],
            sumber=isi["sumber"].map(lambda s: "SINTA" if s == "sinta harvested" else "P3M PENS"),
            dosen=isi["inventor"].map(pemadan.cari),
        )
    )


def _penelitian(isi: pd.DataFrame, pemadan: PemadanNama) -> pd.DataFrame:
    peneliti = isi["semua_peneliti_pens"].astype(object).fillna(isi["ketua"])
    return _urutkan(isi.assign(dosen=peneliti.map(pemadan.cari)))


def _urutkan(isi: pd.DataFrame) -> pd.DataFrame:
    return isi.sort_values(["tahun", "judul_norm"], ascending=[False, True], kind="stable")


def _tabel_luaran(
    nama: str, isi: pd.DataFrame, kolom: list[str], id_dosen: dict[int, int]
) -> dict[str, Tabel]:
    kunci = f"id_{nama}"
    return {
        nama: Tabel(
            (kunci, "judul", "tahun", *kolom),
            [
                (nomor, rapikan(judul), int(tahun), *lainnya)
                for nomor, (judul, tahun, *lainnya) in enumerate(
                    isi[["judul", "tahun", *kolom]].itertuples(index=False), start=1
                )
            ],
        ),
        f"{nama}_dosen": _tabel_tautan(kunci, isi["dosen"], id_dosen),
    }


def _tabel_tautan(kunci: str, dosen: Sequence[set[int]], id_dosen: dict[int, int]) -> Tabel:
    return Tabel(
        (kunci, "id_dosen"),
        [
            (nomor, id_)
            for nomor, himpunan in enumerate(dosen, start=1)
            for id_ in sorted(id_dosen[i] for i in himpunan)
        ],
    )


def _research_group(isi: pd.DataFrame, dosen: pd.DataFrame) -> pd.DataFrame:
    nomor = {str(nama).strip(): i for i, nama in dosen["Nama"].items()}

    def anggota(teks: Any) -> set[int]:
        nama = [] if pd.isna(teks) else [n.strip() for n in str(teks).split(";")]
        return {nomor[n] for n in nama if n in nomor}

    return isi.assign(dosen=isi["anggota_daftar_dosen"].map(anggota)).sort_values(
        ["tahun_sk", "nama_rg"]
    )


def _tabel_research_group(isi: pd.DataFrame, id_dosen: dict[int, int]) -> dict[str, Tabel]:
    return {
        "research_group": Tabel(
            ("id_rg", "nama_rg", "tahun"),
            [
                (nomor, rapikan(nama), int(tahun))
                for nomor, (nama, tahun) in enumerate(
                    zip(isi["nama_rg"], isi["tahun_sk"], strict=True), start=1
                )
            ],
        ),
        "anggota_rg": _tabel_tautan("id_rg", isi["dosen"], id_dosen),
    }


def _log_pembersihan(isi: pd.DataFrame) -> Tabel:
    """Langkah pembersihan menurut jenis data, tanpa nomor aturan dari notebook."""
    urut = sorted(
        isi[["entitas", "aturan", "baris_sebelum", "baris_sesudah"]].itertuples(index=False),
        key=lambda baris: list(LABEL_LOG).index(baris.entitas),
    )
    return Tabel(
        ("urutan", "data", "aturan", "sebelum", "sesudah"),
        [
            (
                nomor,
                LABEL_LOG[baris.entitas],
                re.sub(r"^Aturan [^:]*: ", "", rapikan(baris.aturan)),
                int(baris.baris_sebelum),
                int(baris.baris_sesudah),
            )
            for nomor, baris in enumerate(urut, start=1)
        ],
    )


# Hasil model


def _daftar_luaran(isi: pd.DataFrame) -> list[Luaran]:
    jenis = isi["jenis"] if "jenis" in isi else [""] * len(isi)
    return [
        Luaran(int(tahun), nama_jenis, frozenset(dosen))
        for tahun, nama_jenis, dosen in zip(isi["tahun"], jenis, isi["dosen"], strict=True)
    ]


def _tabel_model(hasil: HasilModel, data_unit: Callable[[str], DataUnit]) -> dict[str, Tabel]:
    historis, model, proyeksi = [], [], []

    def tambah(kode: str, unit: str, nilai: Sequence[float], keluaran: Regresi) -> None:
        kunci = (kode, unit)
        historis.extend(
            (*kunci, tahun, _bulat(n), _bulat(galat))
            for tahun, n, galat in zip(hasil.tahun, nilai, keluaran.galat_loocv, strict=True)
        )
        angka = (keluaran.slope, keluaran.intercept, keluaran.mae, keluaran.rmse, keluaran.r2)
        model.append((*kunci, *map(_bulat, angka)))
        proyeksi.extend(
            (*kunci, tahun, *map(_bulat, titik))
            for tahun, titik in zip(hasil.tahun_proyeksi, keluaran.proyeksi, strict=True)
        )

    for kode in KODE_DI_NOTEBOOK:
        tambah(kode, KODE_INSTITUSI, *_hasil_institusi(hasil, kode))
    for unit in DAFTAR_UNIT:
        if unit.kode != KODE_INSTITUSI:
            for kode, nilai in nilai_unit(data_unit(unit.kode)).items():
                tambah(kode, unit.kode, nilai, regresi(nilai, len(hasil.tahun_proyeksi)))
    kunci = ("kode_indikator", "kode_unit")
    return {
        "nilai_indikator": Tabel((*kunci, "tahun", "nilai", "galat_loocv"), historis),
        "model": Tabel((*kunci, "slope", "intercept", "mae", "rmse", "r2"), model),
        "proyeksi": Tabel(
            (*kunci, "tahun", "nilai_proyeksi", "ci_bawah", "ci_atas", "pi_bawah", "pi_atas"),
            proyeksi,
        ),
    }


def _bulat(angka: float) -> float:
    """Dua angka di belakang koma, dengan hasil yang sama di semua komputer.

    Hitungan yang sama bisa berbeda sangat tipis di komputer lain. Selisih itu dibuang dulu, supaya
    5,465 tidak menjadi 5,46 di satu laptop dan 5,47 di laptop lain. Ditambah 0.0 supaya -0.0
    menjadi 0.0.
    """
    return round(round(angka, 9), 2) + 0.0


def _hasil_institusi(hasil: HasilModel, kode: str) -> tuple[list[float], Regresi]:
    """Angka institusi diambil apa adanya dari notebook."""
    nama = KODE_DI_NOTEBOOK[kode]
    nilai = [float(n) for n in hasil.tabel["historis"][nama]]
    parameter, proyeksi = hasil.tabel["parameter"], hasil.tabel["proyeksi"]
    [baris] = parameter[parameter["kode_indikator"] == nama].to_dict("records")
    titik = proyeksi[proyeksi["kode_indikator"] == nama].sort_values("tahun")
    return nilai, Regresi(
        **{tujuan: float(baris[asal]) for asal, tujuan in KOLOM_PARAMETER.items()},
        galat_loocv=galat_loocv(nilai),
        proyeksi=tuple(titik[list(KOLOM_PROYEKSI)].itertuples(index=False, name=None)),
    )
