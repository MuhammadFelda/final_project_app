"""Pintu data halaman Kegiatan. Ganti isi fungsi ini saat data asli siap."""

from final_project_app.data.contoh.kegiatan import KEGIATAN
from final_project_app.domain.kegiatan import DataKegiatan


def ambil_kegiatan() -> DataKegiatan:
    return KEGIATAN
