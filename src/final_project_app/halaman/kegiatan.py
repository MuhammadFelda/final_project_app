"""Halaman Kegiatan Penelitian & Pengabdian dengan tiga tab, setara dengan Publikasi & HKI."""

from collections.abc import Sequence

import streamlit as st

from final_project_app.bagian.kegiatan import formulir_kegiatan, kegiatan_tambahan
from final_project_app.bagian.kegiatan_luaran import (
    cari_teks,
    kartu_daftar,
    kartu_per_tahun,
    kartu_saringan,
    pilih_rentang_tahun,
)
from final_project_app.data.kegiatan import ambil_kegiatan
from final_project_app.domain.kegiatan import (
    PENELITIAN,
    PENGABDIAN,
    DataKegiatan,
    FilterKegiatan,
    Kegiatan,
    saring_kegiatan,
)
from final_project_app.domain.kpi import Kpi
from final_project_app.domain.unit import Unit
from final_project_app.grafik.per_tahun import Seri
from final_project_app.kerangka.unit import lingkup_unit, unit_terpilih
from final_project_app.komponen.pilihan import tab_halaman
from final_project_app.komponen.tabel import Kolom, teks_potong
from final_project_app.komponen.tombol import tombol
from final_project_app.komponen.umum import baris_kpi, kepala_halaman
from final_project_app.util.format import format_angka, format_persen
from final_project_app.warna import BIRU, BIRU_MUDA

SEMUA_JENIS = "Semua"
KOLOM = [
    Kolom("Tahun", 48, lambda k: k.tahun),
    Kolom("Judul", 290, lambda k: teks_potong(k.judul), kelas="sedang"),
    Kolom("Jenis", 86, lambda k: k.jenis),
    Kolom("Skema", 180, lambda k: teks_potong(k.skema)),
    Kolom("Ketua", 140, lambda k: teks_potong(k.ketua)),
    Kolom("Prodi ketua", 160, lambda k: teks_potong(k.prodi_ketua or "—")),
]


def susun_kpi(data: DataKegiatan, jenis: str | None = None) -> list[Kpi]:
    def porsi(jumlah: int) -> str:
        return (
            f"{format_persen(jumlah / data.total * 100, 1)} dari kegiatan"
            if data.total
            else "Belum ada data"
        )

    if jenis == PENELITIAN:
        return [
            Kpi("cari", "Total penelitian", format_angka(data.penelitian), data.periode.historis),
            Kpi(
                "kalender", "Porsi dari kegiatan", porsi(data.penelitian), "Penelitian & Pengabdian"
            ),
            Kpi("modul", "Total skema", format_angka(data.jumlah_skema), "Skema bertanda"),
            Kpi(
                "dosen",
                "Dosen sebagai ketua",
                format_angka(data.dosen_ketua),
                f"{format_persen(data.persen_tertaut, 0)} nama ketua tertaut",
            ),
        ]
    if jenis == PENGABDIAN:
        return [
            Kpi("modul", "Total pengabdian", format_angka(data.pengabdian), data.periode.historis),
            Kpi(
                "kalender", "Porsi dari kegiatan", porsi(data.pengabdian), "Penelitian & Pengabdian"
            ),
            Kpi("cari", "Total skema", format_angka(data.jumlah_skema), "Skema bertanda"),
            Kpi(
                "dosen",
                "Dosen sebagai ketua",
                format_angka(data.dosen_ketua),
                f"{format_persen(data.persen_tertaut, 0)} nama ketua tertaut",
            ),
        ]
    return [
        Kpi("kalender", "Total kegiatan", format_angka(data.total), data.periode.historis),
        Kpi("cari", "Penelitian", format_angka(data.penelitian), porsi(data.penelitian)),
        Kpi("modul", "Pengabdian", format_angka(data.pengabdian), porsi(data.pengabdian)),
        Kpi(
            "dosen",
            "Dosen sebagai ketua",
            format_angka(data.dosen_ketua),
            f"{format_persen(data.persen_tertaut, 0)} nama ketua tertaut",
        ),
    ]


def catatan_tren(data: DataKegiatan) -> str:
    if not data.per_tahun:
        return f"Periode historis {data.periode.historis}. Data kegiatan belum tercatat."
    skema = ", ".join(f"{nama} ({jumlah})" for nama, jumlah in data.skema_terbanyak)
    return f"Periode {data.periode.historis}. Skema terbanyak: {skema}."


def saringan_kegiatan(
    data: DataKegiatan, daftar: Sequence[Kegiatan], *, jenis_tetap: str | None = None
) -> FilterKegiatan:
    periode = data.periode
    nama = (jenis_tetap or "kegiatan").lower()
    skema = list(dict.fromkeys(kegiatan.skema for kegiatan in daftar))
    with kartu_saringan(nama):
        with st.container(key=f"saringan-{nama}", horizontal=True, vertical_alignment="bottom"):
            kata_kunci = cari_teks("Cari judul atau ketua", nama)
            if jenis_tetap is None:
                jenis = st.segmented_control(
                    "Jenis",
                    [SEMUA_JENIS, PENELITIAN, PENGABDIAN],
                    default=SEMUA_JENIS,
                    required=True,
                )
            else:
                jenis = jenis_tetap
            pilihan_skema = st.selectbox(
                "Skema",
                skema,
                index=None,
                placeholder=f"Semua skema ({data.jumlah_skema})",
                width=210,
                filter_mode=None,
                key=f"skema-{nama}",
            )
            rentang = pilih_rentang_tahun(periode, nama)
        belum_tertaut = st.checkbox(
            f"Hanya ketua yang belum tertaut ke data dosen ({data.ketua_belum_tertaut})",
            key=f"belum-tertaut-{nama}",
        )
    return FilterKegiatan(
        kata_kunci,
        None if jenis == SEMUA_JENIS else jenis,
        None if rentang == (periode.awal, periode.akhir) else rentang,
        pilihan_skema,
        belum_tertaut,
    )


def tombol_tambah(nama: str) -> None:
    if tombol("+ Tambah kegiatan", f"tambah-{nama}", varian="netral", ukuran="mini"):
        formulir_kegiatan()


def _saring_unit(daftar: Sequence[Kegiatan], unit: Unit) -> list[Kegiatan]:
    if unit.jenjang == "prodi":
        return [k for k in daftar if k.prodi_ketua == unit.nama]
    return list(daftar)


def _tampilkan_tab(
    data: DataKegiatan,
    unit: Unit,
    *,
    nama: str,
    satuan: str,
    judul_grafik: str,
    seri: list[Seri],
    jenis_tetap: str | None = None,
) -> None:
    semua_daftar = _saring_unit([*kegiatan_tambahan(), *data.daftar], unit)
    baris_kpi(susun_kpi(data, jenis_tetap))
    kartu_per_tahun(nama, judul_grafik, seri, catatan_tren(data))
    saringan = saringan_kegiatan(data, semua_daftar, jenis_tetap=jenis_tetap)
    hasil = saring_kegiatan(semua_daftar, saringan)
    jumlah_awal = (
        data.total + len(kegiatan_tambahan())
        if jenis_tetap is None and unit.jenjang == "institusi" and saringan == FilterKegiatan()
        else None
    )
    kartu_daftar(
        nama,
        satuan,
        KOLOM,
        hasil,
        saringan,
        "Data pribadi dosen (NIP, NIDN, tanggal lahir) tidak ditampilkan.",
        jumlah=jumlah_awal,
        aksi=lambda: tombol_tambah(nama),
    )


@st.fragment
def isi_tab(unit: Unit) -> None:
    """Dijalankan sendiri saat saringan berubah, setara dengan halaman Publikasi & HKI."""
    data = ambil_kegiatan()
    seri_penelitian = Seri(PENELITIAN, BIRU, {t.tahun: t.penelitian for t in data.per_tahun})
    seri_pengabdian = Seri(PENGABDIAN, BIRU_MUDA, {t.tahun: t.pengabdian for t in data.per_tahun})
    tab_halaman(
        {
            "Semua kegiatan": lambda: _tampilkan_tab(
                data,
                unit,
                nama="kegiatan",
                satuan="kegiatan",
                judul_grafik="Kegiatan per tahun menurut jenis",
                seri=[seri_penelitian, seri_pengabdian],
            ),
            "Penelitian": lambda: _tampilkan_tab(
                data,
                unit,
                nama="penelitian",
                satuan="penelitian",
                judul_grafik="Penelitian per tahun",
                seri=[seri_penelitian],
                jenis_tetap=PENELITIAN,
            ),
            "Pengabdian": lambda: _tampilkan_tab(
                data,
                unit,
                nama="pengabdian",
                satuan="pengabdian",
                judul_grafik="Pengabdian per tahun",
                seri=[seri_pengabdian],
                jenis_tetap=PENGABDIAN,
            ),
        }
    )


lingkup_unit()
kepala_halaman(
    "Kegiatan Penelitian & Pengabdian",
    "Ringkasan, tren, dan daftar kegiatan penelitian serta pengabdian yang menjadi dasar indikator "
    "RIPI.",
)
isi_tab(unit_terpilih())
