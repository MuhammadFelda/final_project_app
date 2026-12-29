"""Tes memakai basis data sendiri, jadi isi basis data dashboard tidak tersentuh."""

import os

import pytest

os.environ["DASHBOARD_DBNAME"] = "dashboard_pens_uji"

from final_project_app.basisdata.isi_data import isi_ulang  # noqa: E402
from final_project_app.basisdata.koneksi import segarkan_data  # noqa: E402


@pytest.fixture(scope="session")
def jumlah_baris() -> dict[str, int]:
    """Jumlah baris tiap tabel setelah basis data uji diisi."""
    return isi_ulang()


@pytest.fixture(autouse=True)
def _data_asli(jumlah_baris) -> None:
    """Tes yang mengganti isi basis data tidak memengaruhi tes berikutnya."""
    segarkan_data()
