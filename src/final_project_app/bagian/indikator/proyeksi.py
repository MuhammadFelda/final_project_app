"""Bagian-bagian halaman Detail & proyeksi."""

import streamlit as st
from markupsafe import Markup

from final_project_app.bagian.indikator.gambar import grafik_riwayat
from final_project_app.domain.capaian import Capaian, Deret, Narasi, teks_rentang, teks_selisih
from final_project_app.domain.indikator import Sumber
from final_project_app.domain.unit import Unit
from final_project_app.grafik.proyeksi import grafik_proyeksi
from final_project_app.komponen.html import gabung, tampil, teks
from final_project_app.komponen.pilihan import expander
from final_project_app.komponen.tabel import Kolom, tabel
from final_project_app.komponen.umum import legenda, tanda
from final_project_app.util.format import (
    TANDA_MINUS,
    format_desimal,
    format_persen,
    format_persen_ringkas,
    format_ringkas,
    format_selisih,
)

LEGENDA = [
    ("Aktual", "grafik-biru"),
    ("Proyeksi", "grafik-amber"),
    ("Rentang 95%", "grafik-amber-pudar"),
    ("Target RIPI", "sukses-700"),
]


def _lencana(isi: str | Markup, warna: str) -> Markup:
    return Markup('<span class="lencana-kotak chip-{} t-12 sedang">{}</span>').format(warna, isi)


# ---------- Kartu ringkasan ----------


def ringkasan_proyeksi(capaian: Capaian, narasi: Narasi | None) -> None:
    indikator, deret = capaian.indikator, capaian.deret
    aktual = deret.historis[-1]
    label = "Tercapai" if capaian.tercapai else "Belum tercapai"
    warna = "sukses" if capaian.tercapai else "bahaya"
    kiri = Markup(
        '<div class="ringkasan-kiri"><p class="deret j8">{lencana}'
        '<span class="t-13 sedang redup">{kode} · proyeksi 2029</span></p>'
        '<p class="ringkasan-nilai"><span>{nilai}</span><b class="t-15 sedang {kelas}">'
        "target {target}% · {selisih}</b></p>"
        '<p class="ringkasan-narasi redup">{narasi}</p></div>'
    ).format(
        lencana=_lencana(Markup("{}{}").format(tanda(capaian.tercapai), label), warna),
        kode=indikator.kode,
        nilai=format_persen(capaian.proyeksi, 1),
        kelas="hijau" if capaian.tercapai else "merah",
        target=indikator.target,
        selisih=teks_selisih(capaian.selisih),
        narasi=narasi.ringkasan if narasi else _kalimat_umum(capaian),
    )
    kanan = Markup(
        '<div class="ringkasan-kanan"><h2 class="t-14 sedang">Posisi terhadap target RIPI 2029'
        '</h2>{}{}<p class="skala-posisi t-12 redup"><span>0%</span>'
        '<b class="semi hijau" style="left:{target}%">Target {target}%</b><span>100%</span></p>'
        "</div>"
    ).format(
        _bar_posisi(f"Aktual {aktual.tahun}", aktual.nilai, indikator.target),
        _bar_posisi("Proyeksi 2029", capaian.proyeksi, indikator.target),
        target=indikator.target,
    )
    tampil(
        Markup('<section class="kartu kartu-bayangan ringkasan-proyeksi">{}{}</section>').format(
            kiri, kanan
        )
    )


def _kalimat_umum(capaian: Capaian) -> str:
    deret = capaian.deret
    awal, aktual = deret.historis[0], deret.historis[-1]
    perlu_per_tahun = (capaian.indikator.target - aktual.nilai) / (2029 - aktual.tahun)
    tren = f"tren saat ini {format_desimal(deret.kemiringan, 1)} poin per tahun"
    pembuka = (
        f"Jika tren {awal.tahun}–{aktual.tahun} berlanjut, nilainya sekitar "
        f"{format_persen(capaian.proyeksi, 1)} pada 2029."
    )
    if perlu_per_tahun <= 0:
        return f"{pembuka} Nilai {aktual.tahun} sudah di atas target, dengan {tren}."
    return (
        f"{pembuka} Agar target tercapai, kenaikannya perlu sekitar "
        f"{format_desimal(perlu_per_tahun, 1)} poin per tahun, sedangkan {tren}."
    )


def _bar_posisi(label: str, nilai: float, target: float) -> Markup:
    """Bar merah dan hijau yang terbelah di titik target, dengan penanda posisi nilai."""
    return Markup(
        '<div class="tumpuk j6"><p class="deret renggang t-13"><span class="redup">{}</span>'
        '<b class="semi">{}</b></p><div class="bar-posisi">'
        '<i style="width:calc({}% - 1px)"></i><i></i>'
        '<b class="{}" style="left:clamp(0px, calc({:.2f}% - 2.5px), calc(100% - 5px))"></b>'
        "</div></div>"
    ).format(label, format_persen(nilai, 1), target, "di-atas" if nilai >= target else "", nilai)


# ---------- Empat kotak angka ----------


def kpi_proyeksi(capaian: Capaian, narasi: Narasi | None) -> None:
    deret = capaian.deret
    proyeksi = deret.proyeksi[-1]
    sebelumnya, aktual = deret.historis[-2:]
    catatan_aktual = narasi.catatan_aktual if narasi else None
    dibatasi = proyeksi.nilai == 100
    kartu = [
        _kartu_nilai(
            f"Aktual {aktual.tahun}",
            format_persen_ringkas(aktual.nilai),
            _perubahan(aktual.nilai - sebelumnya.nilai),
            catatan_aktual
            or f"dibanding {sebelumnya.tahun} ({format_persen_ringkas(sebelumnya.nilai)})",
            grafik_riwayat(deret),
        ),
        _kartu_nilai(
            "Proyeksi 2029",
            format_persen_ringkas(proyeksi.nilai),
            _lencana("dibatasi", "netral")
            if dibatasi
            else _perubahan(proyeksi.nilai - aktual.nilai),
            f"rentang 95%: {format_ringkas(proyeksi.ci[0], 1)}–"
            f"{format_persen_ringkas(proyeksi.ci[1], 1)}",
        ),
        _kartu_nilai(
            "Target RIPI 2029",
            f"{capaian.indikator.target}%",
            "",
            "fase Innovative Polytechnic",
        ),
        _kartu_nilai(
            "Selisih dengan target",
            f"{_teks_poin(capaian.selisih)} poin",
            _lencana("Tercapai", "sukses")
            if capaian.tercapai
            else _lencana("Belum tercapai", "bahaya"),
            "proyeksi 2029 dibanding target",
        ),
    ]
    tampil(Markup('<div class="petak petak-4">{}</div>').format(gabung(kartu)))


def _kartu_nilai(
    label: str, nilai: str, lencana: Markup | str, catatan: str, grafik: Markup | str = ""
) -> Markup:
    return Markup(
        '<div class="kartu kartu-bayangan kartu-nilai"><h3 class="t-13 redup">{}</h3>'
        '<p class="kartu-nilai-angka"><span>{}</span>{}</p><p class="t-12 redup">{}</p>{}</div>'
    ).format(label, nilai, lencana, catatan, grafik)


def _perubahan(nilai: float) -> Markup:
    besar = format_ringkas(abs(nilai), 1)
    return _lencana(f"↑ {besar}", "sukses") if nilai >= 0 else _lencana(f"↓ {besar}", "bahaya")


def _teks_poin(nilai: float) -> str:
    """50 menjadi "+50" dan -7.22 menjadi "−7,2"."""
    return f"{'+' if nilai >= 0 else TANDA_MINUS}{format_ringkas(abs(nilai), 1)}"


# ---------- Grafik ----------


def kartu_grafik(unit: Unit, capaian: Capaian, narasi: Narasi | None) -> None:
    indikator, deret = capaian.indikator, capaian.deret
    awal, akhir = deret.historis[0].tahun, deret.historis[-1].tahun
    judul = narasi.judul_grafik if narasi else indikator.nama_lengkap
    nama_unit = unit.nama if unit.jenjang == "prodi" else unit.kode
    naik = deret.kemiringan >= 0
    with st.container(key="kartu-bayangan-grafik-proyeksi"):
        tampil(
            Markup(
                '<header class="kepala-grafik"><div class="tumpuk j4"><h2 class="t-16 semi">'
                'Tren dan proyeksi {}</h2><p class="t-13 redup">{} · {} · {}–2029</p></div>{}'
                "</header>"
            ).format(indikator.kode, judul, nama_unit, awal, legenda(LEGENDA, "kotak"))
        )
        grafik_proyeksi(deret, indikator.target)
        tampil(
            Markup(
                '<footer class="tumpuk j4"><p class="t-14 sedang">{} rata-rata {} poin per tahun '
                '{}</p><p class="t-13 redup">{} · pita = rentang keyakinan 95%</p></footer>'
            ).format(
                "Naik" if naik else "Turun",
                format_desimal(abs(deret.kemiringan), 1),
                "↗" if naik else "↘",
                _nama_metode(indikator.sumber, deret, awal, akhir),
            )
        )


def _nama_metode(sumber: Sumber, deret: Deret, awal: int, akhir: int) -> str:
    if sumber == Sumber.PENELITIAN_PENGABDIAN:
        return f"Tren linier tahunan {awal}–{akhir}"
    dibatasi = any(titik.nilai in (0, 100) for titik in deret.proyeksi)
    return f"Regresi linier (OLS) data {awal}–{akhir}{', dibatasi 0–100%' if dibatasi else ''}"


# ---------- Tabel dan penjelasan ----------


def _kolom_proyeksi(target: float) -> list[Kolom]:
    return [
        Kolom("Tahun", 56, lambda t: t.tahun),
        Kolom("Proyeksi", 84, lambda t: format_persen(t.nilai), rata="kanan"),
        Kolom("CI 95%", 112, lambda t: teks_rentang(t.ci), rata="kanan"),
        Kolom("PI 95%", 112, lambda t: teks_rentang(t.pi), rata="kanan"),
        Kolom(
            "Ketercapaian", 126, lambda t: format_persen(t.nilai / target * 100, 1), rata="kanan"
        ),
    ]


KOLOM_HISTORIS = [
    Kolom("Tahun", 80, lambda t: t.tahun),
    Kolom("Nilai", 290, lambda t: format_persen(t.nilai), rata="kanan"),
    Kolom("Galat LOOCV", 120, lambda t: format_selisih(t.galat_loocv), rata="kanan"),
]


def tabel_detail(capaian: Capaian) -> None:
    """Tabel proyeksi per tahun dan data historis yang berdampingan."""
    deret = capaian.deret
    with st.container(key="tabel-detail-berdampingan", horizontal=True, wrap=False):
        with st.container(key="tabel-detail-proyeksi"):
            tampil(teks("Proyeksi per tahun", "t-h2", "h2"))
            tampil(tabel(_kolom_proyeksi(capaian.indikator.target), deret.proyeksi))
        with st.container(key="tabel-detail-historis"):
            tampil(teks("Data historis", "t-20 tebal", "h2"))
            with expander(
                "Data historis dan galat LOOCV",
                f"{len(deret.historis)} tahun",
                "historis",
                terbuka=True,
            ):
                tampil(tabel(KOLOM_HISTORIS, deret.historis, sudut="bawah"))


def cara_membaca() -> None:
    with expander("Cara membaca grafik dan rentang keyakinan", "CI vs PI, batas 0–100%", "cara"):
        tampil(
            Markup(
                '<ul class="kartu daftar-cara t-14">'
                "<li>• Garis biru: nilai nyata 2020–2025. Garis amber putus-putus: proyeksi "
                "2026–2029.</li>"
                "<li>• Pita amber (CI 95%): rentang tren rata-rata. PI 95% di tabel: rentang satu "
                "nilai tahunan, jadi lebih lebar.</li>"
                "<li>• Garis putus hijau: target. Proyeksi dibatasi 0–100% karena indikator berupa "
                "persentase.</li></ul>"
            )
        )
