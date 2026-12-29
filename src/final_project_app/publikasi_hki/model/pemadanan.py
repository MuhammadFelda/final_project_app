"""Menautkan nama penulis atau inventor ke daftar dosen.

Aturannya sama dengan yang dipakai notebook. Nama di publikasi sering disingkat ("Rahman A.") atau
salah ketik, jadi setiap nama dibandingkan dengan semua dosen dan diambil skor tertinggi.
"""

import html
import re
import unicodedata
from collections.abc import Iterable
from dataclasses import dataclass
from difflib import SequenceMatcher

import pandas as pd


def _kumpulan(kata: str) -> frozenset[str]:
    return frozenset(kata.split())


GELAR = _kumpulan(
    "prof dr drs ir st sst si mt msc mkom skom ssi msi phd str mtr meng beng amd spd mpd se mm "
    "ssos kom dkk dan and la al"
)
KATA_PENDEK_UMUM = _kumpulan(
    "adi ali ana ani ari asri ayu dea dwi eko ena eva ida ika ina ita lia mia nia nur ria sri tri "
    "umi zen abu esa rio roy"
)
"""Nama pendek yang bukan singkatan walaupun ditulis dengan huruf besar."""
KATA_UMUM = _kumpulan(
    "eko dwi tri sri adi ali budi agus ahmad achmad muhammad mohammad moh nur dian ayu andi wahyu "
    "hendra putra santoso nugroho wibowo iqbal pratama setiawan utomo"
)
"""Dimiliki banyak dosen, jadi tidak cukup untuk memastikan orangnya."""
PEMISAH = (";", " dan ", " & ", " and ", "/")
MIRIP_SATU_KATA = 0.92
MIRIP_SALAH_KETIK = 0.90
PANJANG_SALAH_KETIK = 5


@dataclass(frozen=True)
class Nama:
    kata: tuple[str, ...]
    """Kata yang lebih dari satu huruf, tanpa gelar, sesuai urutannya."""
    inisial: tuple[str, ...]
    singkatan: tuple[str, ...]
    """Inisial yang ditulis menyatu, misalnya "MRA"."""

    @property
    def himpunan(self) -> set[str]:
        return set(self.kata)


def kata_nama(nama: str) -> list[str]:
    """Kata-kata dalam nama: huruf kecil, tanpa aksen dan tanda baca."""
    teks = unicodedata.normalize("NFKD", html.unescape(str(nama)))
    teks = re.sub(r"['’`]", "", teks.encode("ascii", "ignore").decode().lower())
    return re.sub(r"[^a-z0-9\s]", " ", teks).split()


def urai_nama(nama: str) -> Nama:
    kata = [k for k in kata_nama(nama) if k not in GELAR]
    asli = [re.sub(r"[^A-Za-z]", "", k) for k in str(nama).replace(".", " ").split()]
    return Nama(
        tuple(k for k in kata if len(k) > 1),
        tuple(k for k in kata if len(k) == 1),
        tuple(
            k.lower()
            for k in asli
            if 2 <= len(k) <= 3 and k.isupper() and k.lower() not in KATA_PENDEK_UMUM
        ),
    )


class PemadanNama:
    """Pencari dosen dari teks berisi satu atau beberapa nama."""

    def __init__(self, daftar_dosen: Iterable[tuple[int, str]]) -> None:
        """`daftar_dosen` berisi pasangan nomor dan nama."""
        semua = [(nomor, urai_nama(n)) for nomor, n in daftar_dosen if "(lama)" not in n.lower()]
        self._dosen = [(nomor, nama) for nomor, nama in semua if nama.kata]

    def cari(self, teks: str | float) -> set[int]:
        if pd.isna(teks):
            return set()
        teks = html.unescape(str(teks)).replace("...", "")
        for pemisah in PEMISAH:
            teks = teks.replace(pemisah, ",")
        hasil = {self._cari_satu(urai_nama(nama)) for nama in teks.split(",") if nama.strip()}
        return hasil - {None}

    def _cari_satu(self, penulis: Nama) -> int | None:
        terbaik, skor_terbaik = None, 0.0
        if penulis.kata:
            for nomor, dosen in self._dosen:
                skor = _skor(penulis, dosen)
                if skor > skor_terbaik:
                    terbaik, skor_terbaik = nomor, skor
        return terbaik


def _skor(penulis: Nama, dosen: Nama) -> float:
    """Tingkat kecocokan dua nama. Nol berarti dianggap orang yang berbeda."""
    sama = penulis.himpunan & dosen.himpunan
    if len(sama) >= 2:
        return _skor_beberapa_kata(penulis, dosen, sama)
    if sama:
        return _skor_satu_kata(penulis, dosen, next(iter(sama)))
    if len(dosen.himpunan) == len(penulis.himpunan) == 1 and not penulis.inisial:
        mirip = _kemiripan(penulis.kata[0], dosen.kata[0])
        return mirip if mirip >= MIRIP_SATU_KATA else 0
    return 0


def _skor_beberapa_kata(penulis: Nama, dosen: Nama, sama: set[str]) -> float:
    hanya_kata_umum = (
        len(sama) == len(penulis.himpunan) == 2 < len(dosen.himpunan) and sama <= KATA_UMUM
    )
    if hanya_kata_umum:
        # Dua kata umum baru cukup bila inisialnya cocok dengan sisa nama dosen.
        cocok = penulis.inisial and set(penulis.inisial) <= _huruf_awal(dosen, sama)
        return len(sama) + 0.5 if cocok else 0
    return len(sama) + (1.5 if sama == dosen.himpunan else 0)


def _skor_satu_kata(penulis: Nama, dosen: Nama, sama: str) -> float:
    if len(dosen.himpunan) == 1 and len(penulis.himpunan) == 1 and not penulis.inisial:
        return 2
    if penulis.inisial and len(penulis.himpunan) == 1:
        # "A. Rahman": satu nama lengkap di awal atau akhir, sisanya inisial.
        di_tepi = len(dosen.kata) >= 2 and sama in (dosen.kata[0], dosen.kata[-1])
        return 1.5 if di_tepi and set(penulis.inisial) <= _huruf_awal(dosen, {sama}) else 0
    if penulis.singkatan:
        # "MRA Rahman": inisial menyatu yang urutannya sama dengan nama depan dosen.
        sisa = penulis.himpunan - {sama}
        cocok = (
            sisa
            and sisa <= set(penulis.singkatan)
            and len(dosen.kata) >= 2
            and sama == dosen.kata[-1]
            and list("".join(penulis.singkatan)) == [k[0] for k in dosen.kata[:-1]]
        )
        return 1.85 if cocok else 0
    return _skor_salah_ketik(penulis, dosen, sama)


def _skor_salah_ketik(penulis: Nama, dosen: Nama, sama: str) -> float:
    if len(penulis.himpunan) < 2 or len(dosen.himpunan) < 2:
        return 0
    if len(dosen.himpunan) > 2 and sama in KATA_UMUM:
        return 0
    mirip = max(
        (
            _kemiripan(a, b)
            for a in penulis.himpunan - {sama}
            for b in dosen.himpunan - {sama}
            if min(len(a), len(b)) >= PANJANG_SALAH_KETIK and a[0] == b[0]
        ),
        default=0,
    )
    return 1 + mirip if mirip >= MIRIP_SALAH_KETIK else 0


def _huruf_awal(nama: Nama, kecuali: set[str]) -> set[str]:
    return {k[0] for k in nama.kata if k not in kecuali}


def _kemiripan(a: str, b: str) -> float:
    return SequenceMatcher(None, a, b).ratio()
