"""Pintu data modul Penelitian & Pengabdian, dengan fallback kosong bila modul belum diisi."""

from final_project_app.domain.capaian import Deret
from final_project_app.domain.kegiatan import DataKegiatan

_KOSONG = DataKegiatan(
    per_tahun=[],
    jumlah_skema=0,
    skema_terbanyak=[],
    dosen_ketua=0,
    ketua_belum_tertaut=0,
    daftar=[],
)


def ambil_kegiatan() -> DataKegiatan:
    """Ringkasan dan daftar kegiatan penelitian serta pengabdian."""
    try:
        from final_project_app.penelitian_pengabdian import data
    except ImportError:
        return _KOSONG
    return data.ambil_kegiatan()


def ambil_deret() -> dict[str, Deret]:
    """Nilai historis dan proyeksi tingkat institusi untuk setiap kode indikator."""
    try:
        from final_project_app.penelitian_pengabdian import data
    except ImportError:
        return {}
    return data.ambil_deret()
