from collections.abc import Sequence

from markupsafe import Markup

from final_project_app.komponen.html import gabung


def daftar_langkah(langkah: Sequence[tuple[str, str]], gaya: str) -> Markup:
    """Kartu bernomor yang berjajar. `gaya`: "publikasi" atau "kegiatan"."""
    return Markup('<ol class="petak petak-{} langkah-{}">{}</ol>').format(
        len(langkah),
        gaya,
        gabung(
            Markup(
                '<li class="kartu"><span>{}</span><h2>{}</h2><p class="redup">{}</p></li>'
            ).format(nomor, judul, isi)
            for nomor, (judul, isi) in enumerate(langkah, start=1)
        ),
    )
