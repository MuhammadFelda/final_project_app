-- Tabel basis data dashboard, mengikuti Tabel 3.3 dan ERD Gambar 3.8 di skripsi.
-- Kolom yang ditandai "tambahan" tidak ada di Tabel 3.3, tetapi dibutuhkan tampilan.

DROP TABLE IF EXISTS
    pembaruan, log_pembersihan,
    ketercapaian, proyeksi, model, nilai_indikator, indikator,
    anggota_rg, research_group,
    penelitian_dosen, penelitian, hki_dosen, hki, publikasi_dosen, publikasi,
    dosen_tahunan, dosen, unit
CASCADE;

-- Unit dan dosen

CREATE TABLE unit (
    id_unit   integer PRIMARY KEY,
    kode      varchar(60) NOT NULL UNIQUE,  -- tambahan: dipakai di alamat halaman
    nama_unit varchar(100) NOT NULL,
    jenjang   varchar(20) NOT NULL CHECK (jenjang IN ('institusi', 'departemen', 'prodi')),
    id_induk  integer REFERENCES unit
);

CREATE TABLE dosen (
    id_dosen      integer PRIMARY KEY,
    nama          varchar(100) NOT NULL,
    id_unit       integer NOT NULL REFERENCES unit,
    id_departemen integer REFERENCES unit  -- tambahan: bisa berbeda dari induk prodinya
);

CREATE TABLE dosen_tahunan (
    id_dosen integer REFERENCES dosen,
    tahun    integer,
    id_unit  integer NOT NULL REFERENCES unit,
    PRIMARY KEY (id_dosen, tahun)
);

-- Luaran

CREATE TABLE publikasi (
    id_publikasi integer PRIMARY KEY,
    judul        text NOT NULL,
    tahun        integer NOT NULL,
    jenis        varchar(20) NOT NULL CHECK (jenis IN ('jurnal', 'seminar', 'lainnya')),
    kuartil      varchar(2),
    terbitan     text  -- tambahan: nama jurnal atau prosiding
);

CREATE TABLE publikasi_dosen (
    id_publikasi integer REFERENCES publikasi,
    id_dosen     integer REFERENCES dosen,
    PRIMARY KEY (id_publikasi, id_dosen)
);

CREATE TABLE hki (
    id_hki integer PRIMARY KEY,
    judul  text NOT NULL,
    tahun  integer NOT NULL,
    jenis  varchar(50) NOT NULL,
    sumber varchar(50)  -- tambahan
);

CREATE TABLE hki_dosen (
    id_hki   integer REFERENCES hki,
    id_dosen integer REFERENCES dosen,
    PRIMARY KEY (id_hki, id_dosen)
);

CREATE TABLE penelitian (
    id_penelitian integer PRIMARY KEY,
    judul         text NOT NULL,
    tahun         integer NOT NULL
);

CREATE TABLE penelitian_dosen (
    id_penelitian integer REFERENCES penelitian,
    id_dosen      integer REFERENCES dosen,
    PRIMARY KEY (id_penelitian, id_dosen)
);

CREATE TABLE research_group (
    id_rg   integer PRIMARY KEY,
    nama_rg varchar(150) NOT NULL,
    tahun   integer NOT NULL,
    UNIQUE (nama_rg, tahun)
);

CREATE TABLE anggota_rg (
    id_rg    integer REFERENCES research_group,
    id_dosen integer REFERENCES dosen,
    PRIMARY KEY (id_rg, id_dosen)
);

-- Indikator dan hasil model

CREATE TABLE indikator (
    id_indikator integer PRIMARY KEY,
    kode         varchar(10) NOT NULL UNIQUE,
    nama         varchar(200) NOT NULL,
    dasar_hitung varchar(50) NOT NULL,
    target       double precision NOT NULL
);

CREATE TABLE nilai_indikator (
    id_indikator integer REFERENCES indikator,
    id_unit      integer REFERENCES unit,
    tahun        integer,
    nilai        double precision NOT NULL,
    galat_loocv  double precision NOT NULL,  -- tambahan: selisih saat tahun itu tidak ikut dilatih
    PRIMARY KEY (id_indikator, id_unit, tahun)
);

CREATE TABLE model (
    id_indikator integer REFERENCES indikator,
    id_unit      integer REFERENCES unit,
    slope        double precision NOT NULL,
    intercept    double precision NOT NULL,  -- nilai garis regresi pada tahun pertama
    mae          double precision NOT NULL,
    rmse         double precision NOT NULL,
    r2           double precision NOT NULL,  -- tambahan
    PRIMARY KEY (id_indikator, id_unit)
);

CREATE TABLE proyeksi (
    id_indikator   integer REFERENCES indikator,
    id_unit        integer REFERENCES unit,
    tahun          integer,
    nilai_proyeksi double precision NOT NULL,
    ci_bawah       double precision NOT NULL,  -- tambahan: selang keyakinan 95%
    ci_atas        double precision NOT NULL,
    pi_bawah       double precision NOT NULL,  -- tambahan: selang prediksi 95%
    pi_atas        double precision NOT NULL,
    PRIMARY KEY (id_indikator, id_unit, tahun)
);

CREATE TABLE ketercapaian (
    id_indikator        integer REFERENCES indikator,
    id_unit             integer REFERENCES unit,
    tahun               integer,
    persen_ketercapaian double precision NOT NULL,
    status              varchar(20) NOT NULL,
    PRIMARY KEY (id_indikator, id_unit, tahun)
);

-- Tabel tambahan: asal data yang sedang ditampilkan

CREATE TABLE log_pembersihan (
    urutan  integer PRIMARY KEY,
    data    varchar(20) NOT NULL,
    aturan  text NOT NULL,
    sebelum integer NOT NULL,
    sesudah integer NOT NULL
);

CREATE TABLE pembaruan (
    tanggal_data date NOT NULL,  -- tanggal notebook terakhir menulis hasil model
    versi        char(64)  -- dibandingkan dengan isi CSV, supaya data baru dikenali
);
