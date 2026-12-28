"""Pintu data halaman Beranda.

Publikasi, HKI, dan capaian dibaca dari PostgreSQL. Jumlah kegiatan masih data contoh.
"""

from collections import Counter

from final_project_app import rute
from final_project_app.basisdata.koneksi import kueri
from final_project_app.data.contoh.beranda import (
    KEGIATAN_PENELITIAN,
    KEGIATAN_PENGABDIAN,
    KEGIATAN_PER_TAHUN,
)
from final_project_app.data.indikator import ambil_semua_capaian
from final_project_app.domain.beranda import DataBeranda, StatusIndikator, Tahap, TrenTahunan
from final_project_app.domain.capaian import Capaian
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.unit import INSTITUSI
from final_project_app.util.format import format_angka, format_persen


def _per_tahun(tabel: str) -> dict[int, int]:
    baris = kueri(f"SELECT tahun, count(*) AS jumlah FROM {tabel} GROUP BY tahun ORDER BY tahun")
    return {b["tahun"]: b["jumlah"] for b in baris}


def _status_publikasi(capaian: Capaian) -> StatusIndikator:
    indikator = capaian.indikator
    return StatusIndikator(indikator.kode, indikator.nama, capaian.tercapai, capaian.status)


def _status_penelitian(capaian: Capaian) -> StatusIndikator:
    indikator = capaian.indikator
    return StatusIndikator(
        indikator.kode,
        indikator.nama_lengkap,
        capaian.tercapai,
        f"{format_persen(capaian.proyeksi, 1)} · target {indikator.target}%",
    )


def ambil_beranda() -> DataBeranda:
    publikasi, hki = _per_tahun("publikasi"), _per_tahun("hki")
    capaian = ambil_semua_capaian(INSTITUSI)
    per_sumber = {sumber: [c for c in capaian if c.indikator.sumber == sumber] for sumber in Sumber}
    tercapai = Counter(c.indikator.sumber for c in capaian if c.tercapai)
    return DataBeranda(
        jumlah_kegiatan=KEGIATAN_PENELITIAN + KEGIATAN_PENGABDIAN,
        jumlah_publikasi=sum(publikasi.values()),
        jumlah_hki=sum(hki.values()),
        jumlah_indikator=len(capaian),
        tercapai=dict(tercapai),
        tahap=[
            Tahap(
                id="kegiatan",
                label="1 · Kegiatan",
                judul="Penelitian & pengabdian",
                metrik=(
                    ("Penelitian", format_angka(KEGIATAN_PENELITIAN)),
                    ("Pengabdian", format_angka(KEGIATAN_PENGABDIAN)),
                ),
                catatan="Kegiatan yang diketuai dosen, 2021–2026",
                tautan="Lihat daftar kegiatan",
                halaman=rute.KEGIATAN.berkas,
                modul="Modul Penelitian & Pengabdian",
            ),
            Tahap(
                id="luaran",
                label="2 · Luaran",
                judul="Publikasi & HKI",
                metrik=(
                    ("Publikasi", format_angka(sum(publikasi.values()))),
                    ("HKI", format_angka(sum(hki.values()))),
                ),
                catatan=f"Hasil kegiatan dosen yang tercatat, {min(publikasi)}–{max(publikasi)}",
                tautan="Telusuri publikasi & HKI",
                halaman=rute.PUBLIKASI_HKI.berkas,
                modul="Modul publikasi & HKI",
            ),
            Tahap(
                id="capaian",
                label="3 · Capaian",
                judul="Indikator kinerja",
                metrik=tuple(
                    (f"RIPI · {sumber}", f"{tercapai[sumber]}/{len(daftar)}")
                    for sumber, daftar in per_sumber.items()
                ),
                catatan="Proyeksi 2029 terhadap target RIPI, per sumber data: "
                f"{tercapai.total()} dari {len(capaian)} tercapai",
                tautan="Lihat indikator RIPI",
                halaman=rute.INDIKATOR.berkas,
                modul="Kedua modul",
            ),
        ],
        tren=TrenTahunan(kegiatan=KEGIATAN_PER_TAHUN, publikasi=publikasi, hki=hki),
        publikasi_hki=[
            _status_publikasi(c)
            for c in sorted(per_sumber[Sumber.PUBLIKASI_HKI], key=lambda c: c.ketercapaian)
        ],
        penelitian_pengabdian=[
            _status_penelitian(c) for c in per_sumber[Sumber.PENELITIAN_PENGABDIAN]
        ],
    )
