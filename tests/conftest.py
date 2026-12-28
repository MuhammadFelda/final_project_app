"""Tes memakai basis data sendiri, jadi isi basis data dashboard tidak tersentuh."""

import os

import pytest

os.environ["DASHBOARD_DBNAME"] = "dashboard_pens_uji"

from final_project_app.basisdata.isi_data import isi_ulang  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def basis_data() -> dict[str, int]:
    """Jumlah baris tiap tabel setelah basis data uji diisi."""
    return isi_ulang()
