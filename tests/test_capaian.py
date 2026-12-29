from final_project_app.data.indikator import ambil_capaian, ambil_semua_capaian
from final_project_app.data.kegiatan import ambil_deret
from final_project_app.domain.capaian import (
    Capaian,
    Deret,
    Status,
    TitikProyeksi,
    paling_jauh_dari_target,
    teks_rentang,
    teks_selisih,
)
from final_project_app.domain.indikator import DAFTAR_INDIKATOR, Sumber, cari_indikator
from final_project_app.domain.unit import INSTITUSI, cari_unit


def _capaian(kode: str, proyeksi: float | None) -> Capaian:
    if proyeksi is None:
        return Capaian(cari_indikator(kode), None)
    titik = TitikProyeksi(2029, proyeksi, (0, 100), (0, 100))
    return Capaian(cari_indikator(kode), Deret(1.0, (), (titik,)))


def test_status_dibandingkan_dengan_target():
    assert _capaian("LBE4", 50).status == Status.TERCAPAI
    assert _capaian("LBE4", 49.9).status == Status.TIDAK_TERCAPAI
    assert _capaian("LBE4", None).status == Status.MENUNGGU


def test_paling_jauh_melewati_yang_belum_tersedia():
    daftar = [_capaian("LBE4", 45), _capaian("AR2", 20), _capaian("AR1", None)]
    assert paling_jauh_dari_target(daftar).indikator.kode == "AR2"
    assert paling_jauh_dari_target([_capaian("AR1", None)]) is None


def test_teks_selisih_dan_rentang():
    assert teks_selisih(-7.22) == "kurang 7,2 poin"
    assert teks_selisih(7.1) == "lewat 7,1 poin"
    assert teks_rentang((0, 44.57)) == "0–44,57"


def test_institusi_punya_semua_indikator():
    semua = ambil_semua_capaian(INSTITUSI)
    assert [capaian.indikator for capaian in semua] == DAFTAR_INDIKATOR
    publikasi_hki = [c for c in semua if c.indikator.sumber == Sumber.PUBLIKASI_HKI]
    assert all(capaian.tersedia for capaian in publikasi_hki)
    if ambil_deret():
        assert all(capaian.tersedia for capaian in semua)


def test_indikator_khusus_institusi_menunggu_di_departemen():
    dtik = cari_unit("DTIK")
    assert ambil_capaian(dtik, cari_indikator("AR1")).status == Status.MENUNGGU
    assert ambil_capaian(dtik, cari_indikator("LBE4")).tersedia
