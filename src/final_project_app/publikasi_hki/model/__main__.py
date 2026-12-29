"""Perintah untuk memperbarui dashboard setelah notebook dijalankan ulang.

uv run python -m final_project_app.publikasi_hki.model
"""

import argparse
from pathlib import Path

import psycopg
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from final_project_app.publikasi_hki.model.simpan import simpan
from final_project_app.publikasi_hki.model.sumber import (
    HasilModelBermasalahError,
    baca_hasil_model,
    periksa_urutan_jalan,
)
from final_project_app.publikasi_hki.model.susun import periksa_kecocokan_model, susun_tabel

FOLDER_BAWAAN = Path(__file__).parents[5] / "TA Predictive Mining"
"""Folder proyek model yang letaknya bersebelahan dengan folder repo ini."""
PETUNJUK_KONEKSI = (
    "Periksa apakah PostgreSQL menyala dan kata sandi di .streamlit/secrets.toml benar."
)


def folder_model() -> Path:
    """Bagian [hasil_model] di secrets.toml, atau folder bawaan bila tidak diisi."""
    try:
        return Path(st.secrets.get("hasil_model", {}).get("folder", FOLDER_BAWAAN))
    except StreamlitSecretNotFoundError:
        return FOLDER_BAWAAN


def perbarui(folder: Path) -> dict[str, int]:
    hasil = baca_hasil_model(folder)
    if peringatan := periksa_urutan_jalan(folder):
        print(f"Peringatan: {peringatan}")
    if berbeda := periksa_kecocokan_model(hasil):
        print(
            f"Peringatan: model {', '.join(berbeda)} di notebook bukan regresi linear biasa. "
            "Angka institusi mengikuti notebook, tetapi angka departemen dan prodi tetap dihitung "
            "dengan regresi linear."
        )
    print("Menautkan nama penulis ke dosen dan menghitung angka tiap unit...")
    return simpan(susun_tabel(hasil))


def main() -> None:
    parser = argparse.ArgumentParser(description="Ambil hasil notebook terbaru ke dashboard.")
    parser.add_argument("--folder", type=Path, help="folder proyek model, bila bukan yang biasa")
    folder = parser.parse_args().folder or folder_model()
    print(f"Membaca hasil notebook di {folder}")
    try:
        jumlah = perbarui(folder)
    except HasilModelBermasalahError as galat:
        raise SystemExit(
            f"Dashboard tidak diperbarui, data lama tetap dipakai. Yang perlu diperbaiki:\n{galat}"
        ) from None
    except psycopg.Error as galat:
        petunjuk = PETUNJUK_KONEKSI if isinstance(galat, psycopg.OperationalError) else ""
        raise SystemExit(
            f"Dashboard tidak diperbarui, data lama tetap dipakai. {petunjuk}\n{galat}"
        ) from None
    except PermissionError as galat:
        raise SystemExit(
            f"{galat.filename2 or galat.filename} sedang dibuka program lain. Tutup dulu, lalu "
            "ulangi perintah ini."
        ) from None
    print(
        f"Selesai: {jumlah['publikasi']} publikasi, {jumlah['hki']} HKI, dan {jumlah['model']} "
        "model tersimpan. Muat ulang halaman dashboard untuk melihatnya."
    )


if __name__ == "__main__":
    main()
