"""Konfigurasi aplikasi. Nilai sensitif dapat diganti lewat environment variable."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-kunci-ini-saat-dipakai-sungguhan")
    DATABASE = os.path.join(BASE_DIR, "instance", "lacakkirim.db")
    UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # maks 5 MB per unggahan
    # alamat web yang dikirim ke pelanggan lewat WhatsApp (isi bila sudah punya alamat publik)
    PUBLIC_URL = os.environ.get("PUBLIC_URL") or os.environ.get("RENDER_EXTERNAL_URL", "")
    # tampilkan tombol isi-otomatis akun demo di halaman login (set DEMO_LOGIN=0 saat dipakai sungguhan)
    DEMO_LOGIN = os.environ.get("DEMO_LOGIN", "1") == "1"
    # isi 3 pengiriman contoh bila database kosong (berguna untuk demo publik; data hosting gratis bisa ter-reset)
    SEED_CONTOH = os.environ.get("SEED_CONTOH", "0") == "1"
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
