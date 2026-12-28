"""Membuat ulang semua tabel dan mengisinya dari folder isi/.

Jalankan dengan: uv run python -m final_project_app.basisdata.isi_data
"""

import csv
from collections.abc import Iterable, Sequence
from pathlib import Path

import psycopg
from psycopg import sql

from final_project_app.basisdata.pengaturan import pengaturan
from final_project_app.domain.capaian import Status
from final_project_app.domain.indikator import DAFTAR_INDIKATOR
from final_project_app.domain.unit import DAFTAR_UNIT

FOLDER = Path(__file__).parent
TABEL_CSV = (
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
)
"""Urutannya mengikuti kunci asing: tabel yang dirujuk diisi lebih dulu."""

ID_UNIT = {unit.kode: nomor for nomor, unit in enumerate(DAFTAR_UNIT, start=1)}
ID_INDIKATOR = {item.kode: nomor for nomor, item in enumerate(DAFTAR_INDIKATOR, start=1)}
KODE_KE_ID = {"kode_unit": ("id_unit", ID_UNIT), "kode_indikator": ("id_indikator", ID_INDIKATOR)}


def buat_basis_data() -> None:
    """Buat basis datanya bila belum ada."""
    tujuan = pengaturan()
    nama = tujuan.pop("dbname")
    with psycopg.connect(**tujuan, dbname="postgres", autocommit=True) as koneksi:
        ada = koneksi.execute("SELECT 1 FROM pg_database WHERE datname = %s", [nama]).fetchone()
        if not ada:
            koneksi.execute(
                sql.SQL("CREATE DATABASE {} ENCODING 'UTF8' TEMPLATE template0").format(
                    sql.Identifier(nama)
                )
            )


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


def _baca_csv(tabel: str) -> tuple[list[str], list[list]]:
    """Kolom dan baris dari satu file. Kode unit dan indikator diganti dengan id-nya."""
    with open(FOLDER / "isi" / f"{tabel}.csv", encoding="utf-8", newline="") as berkas:
        kepala, *baris = csv.reader(berkas)
    pengganti = [KODE_KE_ID.get(kolom, (kolom, None)) for kolom in kepala]
    kolom = [nama for nama, _ in pengganti]
    return kolom, [
        [
            peta[nilai] if peta else nilai or None
            for nilai, (_, peta) in zip(b, pengganti, strict=True)
        ]
        for b in baris
    ]


def isi_ulang() -> dict[str, int]:
    """Hapus isi lama, lalu isi semua tabel. Mengembalikan jumlah baris tiap tabel."""
    buat_basis_data()
    with psycopg.connect(**pengaturan()) as koneksi, koneksi.cursor() as kursor:
        kursor.execute((FOLDER / "skema.sql").read_text(encoding="utf-8"))
        jumlah = {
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
        for tabel in TABEL_CSV:
            jumlah[tabel] = _salin(kursor, tabel, *_baca_csv(tabel))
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
    return jumlah


def main() -> None:
    try:
        jumlah = isi_ulang()
    except psycopg.OperationalError as galat:
        raise SystemExit(
            f"PostgreSQL tidak bisa dihubungi: {galat}\n"
            "Periksa apakah PostgreSQL menyala dan kata sandi di .streamlit/secrets.toml benar."
        ) from None
    for tabel, baris in jumlah.items():
        print(f"{tabel:18}{baris:>6} baris")
    print("Basis data siap. Jalankan: uv run streamlit run app.py")


if __name__ == "__main__":
    main()
