import pytest

from final_project_app.util import format as f


def test_angka_memakai_titik_ribuan_dan_koma_desimal():
    assert f.format_angka(3644) == "3.644"
    assert f.format_desimal(1234.5) == "1.234,50"
    assert f.format_persen(42.78) == "42,78%"


def test_pembulatan_setengah_selalu_ke_atas():
    assert f.format_desimal(2.5, 0) == "3"


@pytest.mark.parametrize(("nilai", "hasil"), [(50, "50%"), (6.7, "6,7%"), (29.07, "29,07%")])
def test_desimal_hanya_ditulis_bila_perlu(nilai, hasil):
    assert f.format_persen_ringkas(nilai) == hasil


@pytest.mark.parametrize(("nilai", "hasil"), [(5.47, "+5,47"), (-0.88, "−0,88")])
def test_selisih_selalu_bertanda(nilai, hasil):
    assert f.format_selisih(nilai) == hasil


@pytest.mark.parametrize(
    ("daftar", "hasil"),
    [(["AR1"], "AR1"), (["AR1", "AR4"], "AR1 dan AR4"), (["A", "B", "C"], "A, B, dan C")],
)
def test_gabung_daftar(daftar, hasil):
    assert f.gabung_daftar(daftar) == hasil


def test_sebut_bilangan():
    assert f.sebut_bilangan(6) == "enam"
    assert f.sebut_bilangan(12) == "dua belas"
    assert f.sebut_bilangan(13) == "13"
