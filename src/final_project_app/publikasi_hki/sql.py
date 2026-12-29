"""Kueri SQL untuk data.py. Nama tabel dan kolomnya ada di basisdata/skema.sql."""

_DOSEN_UNIT = """
    dosen_unit AS (
        SELECT id_dosen
        FROM dosen JOIN unit AS prodi USING (id_unit)
        LEFT JOIN unit AS departemen ON departemen.id_unit = dosen.id_departemen
        WHERE %(semua)s OR %(unit)s IN (prodi.kode, departemen.kode)
    )
"""
"""Dosen di satu unit beserta unit di bawahnya. Diisi dengan `%(unit)s` dan `%(semua)s`."""

PUBLIKASI = f"""
    WITH {_DOSEN_UNIT}
    SELECT tahun, judul, jenis, kuartil, terbitan,
           array_agg(nama ORDER BY nama) FILTER (WHERE nama IS NOT NULL) AS dosen
    FROM publikasi LEFT JOIN publikasi_dosen USING (id_publikasi) LEFT JOIN dosen USING (id_dosen)
    WHERE %(semua)s OR id_publikasi IN
        (SELECT id_publikasi FROM publikasi_dosen JOIN dosen_unit USING (id_dosen))
    GROUP BY id_publikasi ORDER BY id_publikasi
"""

HKI = f"""
    WITH {_DOSEN_UNIT}
    SELECT tahun, judul, jenis, sumber,
           array_agg(nama ORDER BY nama) FILTER (WHERE nama IS NOT NULL) AS dosen
    FROM hki LEFT JOIN hki_dosen USING (id_hki) LEFT JOIN dosen USING (id_dosen)
    WHERE %(semua)s OR id_hki IN (SELECT id_hki FROM hki_dosen JOIN dosen_unit USING (id_dosen))
    GROUP BY id_hki ORDER BY id_hki
"""

RESEARCH_GROUP = """
    SELECT nama_rg, min(tahun) AS tahun_awal, max(tahun) AS tahun_akhir
    FROM research_group GROUP BY nama_rg
    HAVING max(tahun) = (SELECT max(tahun) FROM research_group)
    ORDER BY nama_rg
"""

DATA_DASAR = f"""
    WITH {_DOSEN_UNIT}
    SELECT
        (SELECT count(DISTINCT id_dosen) FROM dosen_tahunan
         WHERE id_dosen IN (SELECT id_dosen FROM dosen_unit)) AS dosen_tercatat,
        (SELECT count(*) FROM dosen_tahunan JOIN dosen_unit USING (id_dosen)
         WHERE tahun = (SELECT max(tahun) FROM dosen_tahunan)) AS dosen_aktif,
        (SELECT count(*) FROM publikasi WHERE %(semua)s OR id_publikasi IN
            (SELECT id_publikasi FROM publikasi_dosen JOIN dosen_unit USING (id_dosen)))
            AS publikasi,
        (SELECT count(*) FROM hki WHERE %(semua)s OR id_hki IN
            (SELECT id_hki FROM hki_dosen JOIN dosen_unit USING (id_dosen))) AS hki,
        (SELECT count(*) FROM penelitian WHERE %(semua)s OR id_penelitian IN
            (SELECT id_penelitian FROM penelitian_dosen JOIN dosen_unit USING (id_dosen)))
            AS penelitian,
        (SELECT count(*) FROM research_group
         WHERE tahun = (SELECT max(tahun) FROM research_group)) AS research_group
"""

MODEL = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, slope
    FROM model JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
"""

HISTORIS = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, tahun, nilai, galat_loocv
    FROM nilai_indikator JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    ORDER BY tahun
"""

PROYEKSI = """
    SELECT unit.kode AS unit, indikator.kode AS indikator, tahun, nilai_proyeksi,
           ci_bawah, ci_atas, pi_bawah, pi_atas
    FROM proyeksi JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    ORDER BY tahun
"""

PERIODE = """
    SELECT min(tahun) AS awal, max(tahun) AS akhir
    FROM nilai_indikator JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    WHERE dasar_hitung = %(sumber)s AND unit.kode = %(unit)s
"""

KECOCOKAN = """
    SELECT indikator.kode, slope AS kemiringan, r2, mae, rmse
    FROM model JOIN unit USING (id_unit) JOIN indikator USING (id_indikator)
    WHERE dasar_hitung = %(sumber)s AND unit.kode = %(unit)s
    ORDER BY id_indikator
"""

RINGKASAN = """
    WITH aktif AS (SELECT tahun, count(*) AS jumlah FROM dosen_tahunan GROUP BY tahun)
    SELECT
        (SELECT count(*) FROM hki WHERE jenis ILIKE '%paten%') AS paten,
        (SELECT count(*) FROM hki WHERE jenis ILIKE '%hak cipta%') AS hak_cipta,
        (SELECT min(jumlah) FROM aktif) AS dosen_paling_sedikit,
        (SELECT max(jumlah) FROM aktif) AS dosen_paling_banyak,
        (SELECT avg((id_dosen IS NOT NULL)::int) * 100 FROM
            (SELECT DISTINCT ON (id_publikasi) id_dosen
             FROM publikasi LEFT JOIN publikasi_dosen USING (id_publikasi)) AS p
        )::float AS persen_publikasi_tertaut,
        (SELECT avg((id_dosen IS NOT NULL)::int) * 100 FROM
            (SELECT DISTINCT ON (id_hki) id_dosen
             FROM hki LEFT JOIN hki_dosen USING (id_hki)) AS h
        )::float AS persen_hki_tertaut
"""

JUMLAH_PER_TAHUN = {
    "publikasi": "SELECT tahun, count(*) AS jumlah FROM publikasi GROUP BY tahun ORDER BY tahun",
    "hki": "SELECT tahun, count(*) AS jumlah FROM hki GROUP BY tahun ORDER BY tahun",
}

PEMBERSIHAN = "SELECT data, aturan, sebelum, sesudah FROM log_pembersihan ORDER BY urutan"

TANGGAL_DATA = "SELECT tanggal_data FROM pembaruan"
