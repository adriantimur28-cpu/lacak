"""Application factory LacakKirim."""
import os

from flask import Flask, render_template, session

from config import Config

from . import db
from .constants import ALUR_STATUS, BATAS_TERLAMBAT_HARI, STATUS_LIST
from .utils import hitung_hari, info_estimasi, rute_teks, status_berikut


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    os.makedirs(app.config["UPLOAD_DIR"], exist_ok=True)

    # database
    app.teardown_appcontext(db.close_db)
    db.init_db(app)

    # variabel yang tersedia di semua template
    @app.context_processor
    def inject():
        return dict(sesi=session, STATUS_LIST=STATUS_LIST,
                    hitung_hari=hitung_hari, BATAS=BATAS_TERLAMBAT_HARI,
                    estimasi=info_estimasi, rute_teks=rute_teks, ALUR=ALUR_STATUS,
                    status_berikut=status_berikut, DEMO_LOGIN=app.config["DEMO_LOGIN"])

    # route
    from .routes import akun, auth, dashboard, laporan, pengiriman, publik
    for modul in (publik, auth, dashboard, pengiriman, laporan, akun):
        app.register_blueprint(modul.bp)

    # halaman galat
    @app.errorhandler(403)
    def e403(_):
        return render_template("error.html", kode=403, pesan="Anda tidak memiliki akses ke halaman ini."), 403

    @app.errorhandler(404)
    def e404(_):
        return render_template("error.html", kode=404, pesan="Halaman tidak ditemukan."), 404

    return app
