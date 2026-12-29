"""Ikon garis dari Figma, digambar pada kanvas 24 x 24."""

from urllib.parse import quote

from markupsafe import Markup

GAMBAR = {
    "beranda": (
        '<path d="M3 10.5L12 3L21 10.5V20C21 20.2652 20.8946 20.5196 20.7071 20.7071C20.5196 20.8946 20.2652 21 20 21H15V15H9V21H4C3.73478 21 3.48043 20.8946 3.29289 20.7071C3.10536 20.5196 3 20.2652 3 20V10.5Z"/>'
    ),
    "daftar": (
        '<rect x="5" y="4" width="14" height="17" rx="2"/>'
        '<path d="M9 2.5H15V5.5H9ZM9 11H15M9 15.5H13"/>'
    ),
    "banding": ('<path d="M4 21H20M6.5 21V12M12 21V4M17.5 21V9"/>'),
    "menu-samping": ('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4V20"/>'),
    "cari": ('<circle cx="10" cy="10" r="6"/><path d="M21 21L14.5 14.5"/>'),
    "cari-kolom": ('<circle cx="11" cy="11" r="7"/><path d="M20 20L16 16"/>'),
    "buku": (
        '<path d="M4 19V5C4 4.46957 4.21071 3.96086 4.58579 3.58579C4.96086 3.21071 5.46957 3 6 3H20V19H6C5.46957 19 4.96086 19.2107 4.58579 19.5858C4.21071 19.9609 4 20.4696 4 21V19Z"/>'
        '<path d="M8 7H16"/>'
    ),
    "target": (
        '<circle cx="12" cy="12" r="9"/>'
        '<circle cx="12" cy="12" r="5"/>'
        '<circle cx="12" cy="12" r="1"/>'
    ),
    "tren": ('<path d="M3 17L9 11L13 15L21 7M15 7H21V13"/>'),
    "unggah": ('<path d="M12 16V4M7 9L12 4L17 9M4 20H20"/>'),
    "lampu": (
        '<path d="M9 18H15M10 22H14"/>'
        '<path d="M12 2C10.5217 2.01327 9.08563 2.49421 7.89752 3.37389C6.7094 4.25356 5.83029 5.48679 5.38619 6.89683C4.94208 8.30687 4.95578 9.82131 5.42533 11.2231C5.89488 12.6248 6.79616 13.842 8 14.7V17H16V14.7C17.2038 13.842 18.1051 12.6248 18.5747 11.2231C19.0442 9.82131 19.0579 8.30687 18.6138 6.89683C18.1697 5.48679 17.2906 4.25356 16.1025 3.37389C14.9144 2.49421 13.4783 2.01327 12 2Z"/>'
    ),
    "kalender": (
        '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10H21M8 3V7M16 3V7"/>'
    ),
    "dosen": (
        '<circle cx="9" cy="8" r="4"/>'
        '<path d="M2 21C2 17 5 15 9 15C13 15 16 17 16 21"/>'
        '<path d="M17 11C17.7956 11 18.5587 10.6839 19.1213 10.1213C19.6839 9.55871 20 8.79565 20 8C20 7.20435 19.6839 6.44129 19.1213 5.87868C18.5587 5.31607 17.7956 5 17 5M22 21C22 18 20 16 18 15.5"/>'
    ),
    "peringatan": ('<path d="M12 3L2 20H22L12 3ZM12 10V14M12 17V17.5"/>'),
    "info": ('<circle cx="12" cy="12" r="9"/><path d="M12 11V17M12 7.5V8"/>'),
    "modul": (
        '<rect x="3" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="3" width="7" height="7" rx="1.5"/>'
        '<rect x="3" y="14" width="7" height="7" rx="1.5"/>'
        '<rect x="14" y="14" width="7" height="7" rx="1.5"/>'
    ),
    "centang": ('<path d="M20 6L9 17L4 12"/>'),
    "silang": ('<path d="M18 6L6 18M6 6L18 18"/>'),
    "chevron-bawah": ('<path d="M6 9L12 15L18 9"/>'),
    "chevron-kanan": ('<path d="M9 6L15 12L9 18"/>'),
    "filter": ('<path d="M3 5H21L14 13V19L10 21V13L3 5Z"/>'),
    "keluar": ('<path d="M15 4H18A2 2 0 0 1 20 6V18A2 2 0 0 1 18 20H15M10 7L5 12L10 17M5 12H16"/>'),
}


def _alamat_svg(isi: str, warna: str, tebal: float) -> str:
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" '
        f'stroke="{warna}" stroke-width="{tebal:.4g}" stroke-linecap="round" '
        f'stroke-linejoin="round">{isi}</svg>'
    )
    return alamat_data(svg)


def alamat_data(svg: str) -> str:
    """SVG sebagai alamat gambar. `st.html` membuang tag <svg>, tetapi menerima <img>."""
    return f"data:image/svg+xml,{quote(svg)}"


def ikon(nama: str, ukuran: int, warna: str, tebal: float = 2) -> Markup:
    """Ikon sebagai gambar. `warna` dari `warna.py`, `tebal` garis dalam piksel layar."""
    alamat = _alamat_svg(GAMBAR[nama], warna, tebal * 24 / ukuran)
    return Markup('<img class="ikon" alt="" width="{0}" height="{0}" src="{1}">').format(
        ukuran, alamat
    )


def variabel_css() -> str:
    """Semua ikon sebagai variabel CSS, supaya bisa dipasang di dalam widget Streamlit.

    `--ikon-nama` untuk tombol dan dropdown, `--ikon-tebal-nama` untuk menu kiri.
    """
    baris = [
        f'  --ikon-{jenis}{nama}: url("{_alamat_svg(gambar, "black", tebal)}");'
        for nama, gambar in GAMBAR.items()
        for jenis, tebal in (("", 2), ("tebal-", 8 / 3))
    ]
    return ":root {\n" + "\n".join(baris) + "\n}"
