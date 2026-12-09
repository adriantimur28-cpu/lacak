"""Koneksi dan inisialisasi database SQLite."""
import os
import sqlite3

from flask import current_app, g
from werkzeug.security import generate_password_hash

AKUN_DEMO = [
    ("Admin Operasional", "081000000001", "admin123", "admin"),
    ("Kurir Satu", "081000000002", "kurir123", "kurir"),
    ("Kurir Dua", "081000000003", "kurir123", "kurir"),
    ("Manajer Layanan", "081000000004", "manajer123", "manajer"),
]


# kolom yang ditambahkan setelah versi pertama (agar database lama tetap bisa dipakai)
KOLOM_BARU = [
    ("kota_asal", "TEXT"),
    ("kota_tujuan", "TEXT"),
    ("layanan", "TEXT NOT NULL DEFAULT 'Reguler'"),
    ("jarak_km", "REAL"),
    ("estimasi_hari", "INTEGER"),
    ("no_hp_penerima", "TEXT"),
]


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(_=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(app):
    """Buat tabel (bila belum ada) dan isi akun demo pada database kosong."""
    os.makedirs(os.path.dirname(app.config["DATABASE"]), exist_ok=True)
    db = sqlite3.connect(app.config["DATABASE"])
    with app.open_resource("schema.sql") as f:
        db.executescript(f.read().decode("utf-8"))
    ada = {r[1] for r in db.execute("PRAGMA table_info(pengiriman)")}
    for nama, ddl in KOLOM_BARU:
        if nama not in ada:
            db.execute(f"ALTER TABLE pengiriman ADD COLUMN {nama} {ddl}")
    if db.execute("SELECT COUNT(*) FROM pengguna").fetchone()[0] == 0:
        for nama, hp, pw, peran in AKUN_DEMO:
            db.execute("INSERT INTO pengguna (nama,no_telepon,password_hash,peran) VALUES (?,?,?,?)",
                       (nama, hp, generate_password_hash(pw), peran))
    db.commit()
    if app.config.get("SEED_CONTOH") and db.execute("SELECT COUNT(*) FROM pengiriman").fetchone()[0] == 0:
        _isi_contoh(db)
    db.close()


def _isi_contoh(db):
    """Tiga pengiriman contoh agar pengunjung demo langsung melihat data."""
    from datetime import datetime, timedelta
    from .lokasi import hitung_estimasi
    kurir = {r[0]: r[1] for r in db.execute("SELECT nama, id_pengguna FROM pengguna WHERE peran='kurir'")}
    admin = db.execute("SELECT id_pengguna FROM pengguna WHERE peran='admin' LIMIT 1").fetchone()[0]
    fmt = "%Y-%m-%d %H:%M:%S"
    contoh = [  # resi, penerima, alamat, barang, asal, tujuan, kurir, umur(hari), [(status, lokasi, catatan)]
        ("LK-0001", "Rina Kartika", "Jl. Merdeka 12", "Paket elektronik", "Jakarta", "Bandung", "Kurir Satu", 1,
         [("Diterima", "Jakarta", "Pengiriman dibuat"), ("Dalam Perjalanan", "Hub Cirebon", "Berangkat dari hub")]),
        ("LK-0002", "Agus Salim", "Jl. Pemuda 8", "Dokumen kontrak", "Jakarta", "Semarang", "Kurir Dua", 4,
         [("Diterima", "Jakarta", "Pengiriman dibuat"), ("Dikemas", "Gudang Jakarta", ""), ("Terkirim", "Alamat penerima", "")]),
        ("LK-0003", "Putu Ayu", "Jl. Sunset Road 3", "Oleh-oleh", "Jakarta", "Denpasar", "Kurir Satu", 8,
         [("Diterima", "Jakarta", "Pengiriman dibuat"), ("Dalam Perjalanan", "Hub Surabaya", "")]),
    ]
    for resi, penerima, alamat, barang, asal, tujuan, nk, umur, riwayat in contoh:
        jarak, hari = hitung_estimasi(asal, tujuan, "Reguler")
        mulai = datetime.now() - timedelta(days=umur)
        db.execute("""INSERT INTO pengiriman (no_resi,nama_pengirim,nama_penerima,alamat_tujuan,deskripsi_barang,berat_kg,
                      id_kurir,status_terakhir,tgl_dibuat,kota_asal,kota_tujuan,layanan,jarak_km,estimasi_hari)
                      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (resi, "Toko Maju Jaya", penerima, alamat, barang, 2.0, kurir.get(nk), riwayat[-1][0],
                    mulai.strftime(fmt), asal, tujuan, "Reguler", jarak, hari))
        for i, (st, lok, cat) in enumerate(riwayat):
            waktu = (mulai + timedelta(hours=6 * i)).strftime(fmt)
            db.execute("INSERT INTO status_pengiriman (no_resi,status,lokasi,catatan,waktu,id_pengguna) VALUES (?,?,?,?,?,?)",
                       (resi, st, lok, cat, waktu, admin if i == 0 else kurir.get(nk)))
        if riwayat[-1][0] == "Terkirim":
            db.execute("INSERT INTO bukti_serah_terima (no_resi,nama_penerima_aktual,waktu_serah) VALUES (?,?,?)",
                       (resi, penerima, (mulai + timedelta(hours=12)).strftime(fmt)))
    db.commit()
