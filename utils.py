"""Fungsi bantu: waktu, nomor resi, keterlambatan, estimasi, dan progres."""
from datetime import datetime, timedelta

from .constants import ALUR_STATUS, BATAS_TERLAMBAT_HARI

FORMAT_WAKTU = "%Y-%m-%d %H:%M:%S"
BULAN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]


def sekarang():
    return datetime.now().strftime(FORMAT_WAKTU)


def format_tanggal(dt):
    return f"{dt.day} {BULAN[dt.month - 1]} {dt.year}"


def hitung_hari(tgl_str):
    return (datetime.now() - datetime.strptime(tgl_str, FORMAT_WAKTU)).days


def terlambat(row):
    """Terlambat bila melewati estimasi; untuk data lama (tanpa estimasi) dipakai batas bawaan."""
    batas = row["estimasi_hari"] or BATAS_TERLAMBAT_HARI
    return row["status_terakhir"] != "Terkirim" and hitung_hari(row["tgl_dibuat"]) > batas


def info_estimasi(row):
    """Ringkasan rute & estimasi satu pengiriman; None untuk data lama yang belum punya estimasi."""
    if row["estimasi_hari"] is None:
        return None
    dibuat = datetime.strptime(row["tgl_dibuat"], FORMAT_WAKTU)
    hari = row["estimasi_hari"]
    return dict(asal=row["kota_asal"], tujuan=row["kota_tujuan"], layanan=row["layanan"],
                jarak=row["jarak_km"], hari=hari,
                tiba=format_tanggal(dibuat + timedelta(days=hari)),
                sisa=hari - hitung_hari(row["tgl_dibuat"]),
                selesai=row["status_terakhir"] == "Terkirim")


def rute_teks(row):
    if row["kota_asal"] and row["kota_tujuan"]:
        return f"{row['kota_asal']} → {row['kota_tujuan']}"
    return "-"


def progres(riwayat, status_terakhir):
    """Persen perjalanan (0-100) dari status terbaru yang termasuk alur normal.
    'Tertunda' tidak menggeser progres. `riwayat` diurutkan dari yang terbaru."""
    for status in [r["status"] for r in riwayat] + [status_terakhir]:
        if status in ALUR_STATUS:
            return round(ALUR_STATUS.index(status) / (len(ALUR_STATUS) - 1) * 100)
    return 0


def buat_resi(db):
    """Nomor resi berurutan: LK-0001, LK-0002, ..."""
    baris = db.execute("""SELECT no_resi FROM pengiriman
                          ORDER BY CAST(substr(no_resi, 4) AS INTEGER) DESC LIMIT 1""").fetchone()
    nomor = int(baris["no_resi"].split("-")[1]) + 1 if baris else 1
    return f"LK-{nomor:04d}"


def status_berikut(status):
    """Status berikutnya pada alur normal (untuk saran pada form kurir)."""
    from .constants import ALUR_STATUS
    if status in ALUR_STATUS and status != ALUR_STATUS[-1]:
        return ALUR_STATUS[ALUR_STATUS.index(status) + 1]
    return status if status in ALUR_STATUS else "Dalam Perjalanan"
