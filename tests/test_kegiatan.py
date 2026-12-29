import pytest

from final_project_app.domain.kegiatan import PENELITIAN, PENGABDIAN, FilterKegiatan, Kegiatan

TERTAUT = Kegiatan(2025, "Sistem IoT Tambak", PENELITIAN, "Mandiri", "Amang", "S3 Siber")
BELUM_TERTAUT = Kegiatan(2024, "Pelatihan Guru", PENGABDIAN, "Penugasan", "Riyanto")


@pytest.mark.parametrize(
    ("saringan", "tertaut", "belum_tertaut"),
    [
        (FilterKegiatan(), True, True),
        (FilterKegiatan(kata_kunci=" iot "), True, False),
        (FilterKegiatan(kata_kunci="riyanto"), False, True),
        (FilterKegiatan(jenis=PENGABDIAN), False, True),
        (FilterKegiatan(tahun=(2025, 2026)), True, False),
        (FilterKegiatan(skema="Mandiri"), True, False),
        (FilterKegiatan(hanya_belum_tertaut=True), False, True),
        (FilterKegiatan(tahun=(2025, 2025), jenis=PENGABDIAN), False, False),
    ],
)
def test_filter(saringan, tertaut, belum_tertaut):
    assert saringan.cocok(TERTAUT) is tertaut
    assert saringan.cocok(BELUM_TERTAUT) is belum_tertaut
