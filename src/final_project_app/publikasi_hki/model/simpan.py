"""Menyimpan hasil notebook ke PostgreSQL dan ke CSV di publikasi_hki/hasil/."""

import csv
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from final_project_app.basisdata.isi_data import DAFTAR_TABEL, FOLDER_HASIL, isi_ulang
from final_project_app.publikasi_hki.model.susun import Tabel


def simpan(tabel: dict[str, Tabel], tujuan: Path = FOLDER_HASIL) -> dict[str, int]:
    """Isi basis data, lalu perbarui CSV-nya. Mengembalikan jumlah baris tiap tabel.

    CSV baru ditulis ke folder sementara dan baru menggantikan yang lama setelah basis data
    berhasil diisi. Jadi bila ada yang gagal di tengah jalan, data lama tidak berubah.
    """
    with TemporaryDirectory(dir=tujuan.parent) as sementara:
        folder_baru = Path(sementara)
        for nama in DAFTAR_TABEL:
            _tulis_csv(folder_baru / f"{nama}.csv", tabel[nama])
        jumlah = isi_ulang(folder_baru)
        for berkas in list(folder_baru.iterdir()):
            os.replace(berkas, tujuan / berkas.name)
    return jumlah


def _tulis_csv(letak: Path, isi: Tabel) -> None:
    with open(letak, "w", encoding="utf-8", newline="") as berkas:
        penulis = csv.writer(berkas, lineterminator="\n")
        penulis.writerow(isi.kolom)
        penulis.writerows(isi.baris)
