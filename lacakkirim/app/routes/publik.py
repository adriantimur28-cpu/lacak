"""Halaman publik: pelacakan paket tanpa login."""
from flask import Blueprint, flash, redirect, render_template, request, url_for

from ..db import get_db
from ..utils import info_estimasi, progres

bp = Blueprint("publik", __name__)


@bp.route("/")
def beranda():
    return redirect(url_for("publik.lacak"))


@bp.route("/lacak", methods=["GET", "POST"])
def lacak():
    resi = (request.values.get("resi") or "").strip().upper()
    data = riwayat = bukti = est = None
    persen = 0
    if resi:
        db = get_db()
        data = db.execute("SELECT * FROM pengiriman WHERE no_resi=?", (resi,)).fetchone()
        if data:
            riwayat = db.execute("SELECT * FROM status_pengiriman WHERE no_resi=? ORDER BY waktu DESC, id_status DESC",
                                 (resi,)).fetchall()
            bukti = db.execute("SELECT * FROM bukti_serah_terima WHERE no_resi=?", (resi,)).fetchone()
            est = info_estimasi(data)
            persen = progres(riwayat, data["status_terakhir"])
        else:
            flash(f"Nomor resi {resi} tidak ditemukan. Periksa kembali penulisannya.", "err")
    return render_template("lacak.html", resi=resi, data=data, riwayat=riwayat, bukti=bukti,
                           est=est, persen=persen)
