from final_project_app.gaya import BERKAS, FOLDER


def test_css_tidak_memuat_tanda_kurang_dari():
    """`st.html` membuang seluruh gaya bila ada tanda "<" di dalam file CSS."""
    for nama in BERKAS:
        assert "<" not in (FOLDER / nama).read_text(encoding="utf-8"), nama
