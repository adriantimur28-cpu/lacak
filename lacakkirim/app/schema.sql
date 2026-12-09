CREATE TABLE IF NOT EXISTS pengguna (
    id_pengguna INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    no_telepon TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    peran TEXT NOT NULL CHECK (peran IN ('admin','kurir','manajer')),
    aktif INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS pengiriman (
    no_resi TEXT PRIMARY KEY,
    nama_pengirim TEXT NOT NULL,
    nama_penerima TEXT NOT NULL,
    alamat_tujuan TEXT NOT NULL,
    deskripsi_barang TEXT NOT NULL,
    berat_kg REAL NOT NULL DEFAULT 0,
    id_kurir INTEGER REFERENCES pengguna(id_pengguna),
    status_terakhir TEXT NOT NULL DEFAULT 'Diterima',
    tgl_dibuat TEXT NOT NULL,
    kota_asal TEXT,
    kota_tujuan TEXT,
    layanan TEXT NOT NULL DEFAULT 'Reguler',
    jarak_km REAL,
    estimasi_hari INTEGER,
    no_hp_penerima TEXT
);
CREATE TABLE IF NOT EXISTS status_pengiriman (
    id_status INTEGER PRIMARY KEY AUTOINCREMENT,
    no_resi TEXT NOT NULL REFERENCES pengiriman(no_resi) ON DELETE CASCADE,
    status TEXT NOT NULL,
    lokasi TEXT,
    catatan TEXT,
    waktu TEXT NOT NULL,
    id_pengguna INTEGER REFERENCES pengguna(id_pengguna)
);
CREATE TABLE IF NOT EXISTS bukti_serah_terima (
    id_bukti INTEGER PRIMARY KEY AUTOINCREMENT,
    no_resi TEXT NOT NULL REFERENCES pengiriman(no_resi) ON DELETE CASCADE,
    nama_penerima_aktual TEXT,
    berkas_foto TEXT,
    waktu_serah TEXT NOT NULL
);
