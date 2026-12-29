"""Membuat semua tabel dan mengisinya dari CSV di publikasi_hki/hasil/."""

import csv
import hashlib
from collections.abc import Iterable, Sequence
from functools import lru_cache
from pathlib import Path

import psycopg
from psycopg import sql

from final_project_app.basisdata.pengaturan import sambungkan
from final_project_app.domain.capaian import Status
from final_project_app.domain.indikator import DAFTAR_INDIKATOR
from final_project_app.domain.unit import DAFTAR_UNIT

SKEMA = Path(__file__).parent / "skema.sql"
FOLDER_HASIL = Path(__file__).parents[1] / "publikasi_hki" / "hasil"
"""CSV yang ditulis publikasi_hki/model/."""

DAFTAR_TABEL = (
    "dosen",
    "dosen_tahunan",
    "publikasi",
    "publikasi_dosen",
    "hki",
    "hki_dosen",
    "penelitian",
    "penelitian_dosen",
    "research_group",
    "anggota_rg",
    "nilai_indikator",
    "model",
    "proyeksi",
    "log_pembersihan",
    "pembaruan",
)
"""Urutannya mengikuti kunci asing: tabel yang dirujuk diisi lebih dulu."""

ID_UNIT = {unit.kode: nomor for nomor, unit in enumerate(DAFTAR_UNIT, start=1)}
ID_INDIKATOR = {item.kode: nomor for nomor, item in enumerate(DAFTAR_INDIKATOR, start=1)}
KODE_KE_ID = {
    "kode_unit": ("id_unit", ID_UNIT),
    "kode_departemen": ("id_departemen", ID_UNIT),
    "kode_indikator": ("id_indikator", ID_INDIKATOR),
}


def isi_ulang(folder: Path = FOLDER_HASIL) -> dict[str, int]:
    """Hapus isi lama, lalu isi semua tabel. Mengembalikan jumlah baris tiap tabel.

    Semuanya satu transaksi, jadi bila ada yang gagal isi lamanya tetap utuh.
    """
    versi = versi_isi(folder)
    with sambungkan() as koneksi, koneksi.cursor() as kursor:
        kursor.execute(SKEMA.read_text(encoding="utf-8"))
        jumlah = _isi_unit_dan_indikator(kursor)
        for tabel in DAFTAR_TABEL:
            jumlah[tabel] = _salin(kursor, tabel, *_baca_csv(folder / f"{tabel}.csv"))
        kursor.execute(
            """
            INSERT INTO ketercapaian
            SELECT id_indikator, id_unit, tahun, nilai_proyeksi / target * 100,
                   CASE WHEN nilai_proyeksi >= target THEN %s ELSE %s END
            FROM proyeksi JOIN indikator USING (id_indikator)
            """,
            [Status.TERCAPAI, Status.TIDAK_TERCAPAI],
        )
        jumlah["ketercapaian"] = kursor.rowcount
        kursor.execute("UPDATE pembaruan SET versi = %s", [versi])
    return jumlah


def versi_isi(folder: Path = FOLDER_HASIL) -> str:
    """Penanda isi semua sumber tabel. Berubah bila ada satu huruf pun yang berubah."""
    berkas = [SKEMA, *(folder / f"{tabel}.csv" for tabel in DAFTAR_TABEL)]
    return _hitung_versi(tuple((b, b.stat().st_mtime_ns if b.exists() else None) for b in berkas))


@lru_cache(maxsize=2)
def _hitung_versi(berkas: tuple[tuple[Path, int | None], ...]) -> str:
    """Isi file baru dibaca lagi bila waktu ubahnya berganti, supaya halaman tetap cepat."""
    versi = hashlib.sha256(repr((DAFTAR_UNIT, DAFTAR_INDIKATOR)).encode())
    for letak, waktu_ubah in berkas:
        versi.update(letak.read_bytes() if waktu_ubah else b"tidak ada")
    return versi.hexdigest()


def _isi_unit_dan_indikator(kursor: psycopg.Cursor) -> dict[str, int]:
    return {
        "unit": _salin(
            kursor,
            "unit",
            ["id_unit", "kode", "nama_unit", "jenjang", "id_induk"],
            (
                (ID_UNIT[u.kode], u.kode, u.nama, u.jenjang, ID_UNIT.get(u.kode_induk))
                for u in DAFTAR_UNIT
            ),
        ),
        "indikator": _salin(
            kursor,
            "indikator",
            ["id_indikator", "kode", "nama", "dasar_hitung", "target"],
            (
                (ID_INDIKATOR[i.kode], i.kode, i.nama_lengkap, i.sumber, i.target)
                for i in DAFTAR_INDIKATOR
            ),
        ),
    }


def _salin(
    kursor: psycopg.Cursor, tabel: str, kolom: Sequence[str], baris: Iterable[Sequence]
) -> int:
    perintah = sql.SQL("COPY {} ({}) FROM STDIN").format(
        sql.Identifier(tabel), sql.SQL(", ").join(map(sql.Identifier, kolom))
    )
    with kursor.copy(perintah) as salinan:
        for isi in baris:
            salinan.write_row(isi)
    return kursor.rowcount


def _baca_csv(letak: Path) -> tuple[list[str], list[list]]:
    """Kolom dan baris dari satu file. Kode unit dan indikator diganti dengan id-nya."""
    with open(letak, encoding="utf-8-sig", newline="") as berkas:
        kepala, *baris = csv.reader(berkas)
    pengganti = [KODE_KE_ID.get(kolom, (kolom, None)) for kolom in kepala]
    kolom = [nama for nama, _ in pengganti]
    return kolom, [
        [
            (peta[nilai] if peta else nilai) if nilai else None
            for nilai, (_, peta) in zip(b, pengganti, strict=True)
        ]
        for b in baris
    ]
