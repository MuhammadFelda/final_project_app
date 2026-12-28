from final_project_app.data.kelola_data import ambil_skema
from final_project_app.domain.kelola_data import Penanda, Skema, indikator_dari_skema

ATURAN = ambil_skema().aturan


def test_skema_tanpa_penanda_tidak_masuk_indikator():
    assert indikator_dari_skema(Skema("Mandiri", "Penelitian", 1), [], ATURAN) == []


def test_jenis_kegiatan_ikut_menentukan_indikator():
    penelitian = Skema("Terapan", "Penelitian", 1)
    pengabdian = Skema("Penugasan", "Pengabdian kepada Masyarakat", 1)
    assert indikator_dari_skema(penelitian, [Penanda.TEMATIK], ATURAN) == ["AR6", "AR10"]
    assert indikator_dari_skema(pengabdian, [Penanda.TEMATIK], ATURAN) == ["AR7"]
