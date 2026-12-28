"""Pintu data halaman Ekspor laporan: bagian yang bisa dimasukkan ke laporan."""

from dataclasses import dataclass

from final_project_app.basisdata.koneksi import kueri
from final_project_app.data.contoh.beranda import KEGIATAN_PENELITIAN, KEGIATAN_PENGABDIAN
from final_project_app.domain.indikator import Sumber


@dataclass(frozen=True)
class BagianLaporan:
    id: str
    label: str
    jumlah_baris: int
    dipilih_awal: bool = False


_JUMLAH = """
    WITH institusi AS (SELECT id_unit FROM unit WHERE kode = 'PENS'),
    indikator_sumber AS (SELECT id_indikator FROM indikator WHERE dasar_hitung = %(sumber)s)
    SELECT
        (SELECT count(*) FROM indikator_sumber) AS indikator,
        (SELECT count(*) FROM proyeksi JOIN institusi USING (id_unit)
            JOIN indikator_sumber USING (id_indikator)) AS proyeksi,
        (SELECT count(*) FROM nilai_indikator JOIN institusi USING (id_unit)
            JOIN indikator_sumber USING (id_indikator)) AS deret_waktu,
        (SELECT count(*) FROM publikasi) AS publikasi,
        (SELECT count(*) FROM hki) AS hki
"""


def ambil_bagian_laporan() -> dict[str, list[BagianLaporan]]:
    """Bagian laporan per kelompok, dengan jumlah barisnya di tingkat institusi."""
    [luaran] = kueri(_JUMLAH, {"sumber": Sumber.PUBLIKASI_HKI.value})
    [kegiatan] = kueri(_JUMLAH, {"sumber": Sumber.PENELITIAN_PENGABDIAN.value})
    jumlah_kegiatan = KEGIATAN_PENELITIAN + KEGIATAN_PENGABDIAN
    return {
        Sumber.PUBLIKASI_HKI: [
            BagianLaporan("indikator-publikasi-hki", "Indikator RIPI", luaran["indikator"], True),
            BagianLaporan("proyeksi", "Proyeksi per tahun", luaran["proyeksi"]),
            BagianLaporan("deret-waktu", "Deret waktu", luaran["deret_waktu"]),
            BagianLaporan("publikasi", "Publikasi", luaran["publikasi"]),
            BagianLaporan("hki", "HKI", luaran["hki"]),
        ],
        Sumber.PENELITIAN_PENGABDIAN: [
            BagianLaporan("indikator-kegiatan", "Indikator RIPI", kegiatan["indikator"], True),
            BagianLaporan("kegiatan", "Kegiatan Penelitian & Pengabdian", jumlah_kegiatan),
        ],
        "Lainnya": [BagianLaporan("metode", "Catatan metode", 5)],
    }
