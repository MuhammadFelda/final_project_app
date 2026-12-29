"""Garis halus untuk grafik. Rumusnya disamakan dengan lengkungan garis di Figma."""

from collections.abc import Iterator, Sequence

Titik = tuple[float, float]

KELENGKUNGAN = 0.18
POTONGAN = 24


def _pasang(*titik: Titik) -> Iterator[tuple[float, ...]]:
    """Kumpulkan semua x, lalu semua y."""
    return zip(*titik, strict=True)


def _segmen(titik: Sequence[Titik]) -> list[tuple[Titik, Titik, Titik, Titik]]:
    """Titik awal, dua titik kendali, dan titik akhir (kurva Bezier) tiap segmen."""
    hasil = []
    for i in range(len(titik) - 1):
        mulai, akhir = titik[i], titik[i + 1]
        sebelum = titik[i - 1] if i else mulai
        sesudah = titik[i + 2] if i + 2 < len(titik) else akhir
        kendali_1 = tuple(
            m + (a - s) * KELENGKUNGAN for m, a, s in zip(mulai, akhir, sebelum, strict=True)
        )
        kendali_2 = tuple(
            a - (s - m) * KELENGKUNGAN for a, s, m in zip(akhir, sesudah, mulai, strict=True)
        )
        hasil.append((mulai, kendali_1, kendali_2, akhir))
    return hasil


def titik_kurva(titik: Sequence[Titik]) -> list[Titik]:
    """Garis halus sebagai deretan titik rapat, untuk digambar Plotly."""
    hasil = [titik[0]]
    for p0, p1, p2, p3 in _segmen(titik):
        for n in range(1, POTONGAN + 1):
            t = n / POTONGAN
            u = 1 - t
            hasil.append(
                tuple(
                    u**3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t**3 * d
                    for a, b, c, d in _pasang(p0, p1, p2, p3)
                )
            )
    return hasil


def path_kurva(titik: Sequence[Titik]) -> str:
    """Garis halus sebagai atribut `d` pada SVG."""
    awal = "M{:.2f},{:.2f}".format(*titik[0])
    return awal + "".join(
        "C{:.2f},{:.2f} {:.2f},{:.2f} {:.2f},{:.2f}".format(*p1, *p2, *p3)
        for _, p1, p2, p3 in _segmen(titik)
    )


def path_area(titik: Sequence[Titik], y_dasar: float) -> str:
    """Area tertutup di antara garis halus dan garis dasar."""
    return f"{path_kurva(titik)}L{titik[-1][0]:.2f},{y_dasar:.2f}L{titik[0][0]:.2f},{y_dasar:.2f}Z"
