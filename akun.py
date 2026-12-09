"""Kelola akun pengguna (khusus admin)."""
import sqlite3

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import generate_password_hash

from ..auth import login_required
from ..constants import PERAN
from ..db import get_db

bp = Blueprint("akun", __name__, url_prefix="/akun")


@bp.route("/", methods=["GET", "POST"])
@login_required("admin")
def index():
    db = get_db()
    if request.method == "POST":
        f = request.form
        aksi = f.get("aksi")
        if aksi == "tambah":
            if not (f.get("nama") and f.get("no_telepon") and len(f.get("password", "")) >= 6) or f.get("peran") not in PERAN:
                flash("Lengkapi data; kata sandi minimal 6 karakter.", "err")
            else:
                try:
                    db.execute("INSERT INTO pengguna (nama,no_telepon,password_hash,peran) VALUES (?,?,?,?)",
                               (f["nama"].strip(), f["no_telepon"].strip(), generate_password_hash(f["password"]), f["peran"]))
                    db.commit()
                    flash("Akun ditambahkan.", "ok")
                except sqlite3.IntegrityError:
                    flash("Nomor telepon sudah terdaftar.", "err")
        elif aksi == "toggle":
            uid = int(f["id"])
            if uid == session["uid"]:
                flash("Anda tidak dapat menonaktifkan akun sendiri.", "err")
            else:
                db.execute("UPDATE pengguna SET aktif = 1 - aktif WHERE id_pengguna=?", (uid,))
                db.commit()
                flash("Status akun diubah.", "ok")
        elif aksi == "reset":
            if len(f.get("password", "")) < 6:
                flash("Kata sandi baru minimal 6 karakter.", "err")
            else:
                db.execute("UPDATE pengguna SET password_hash=? WHERE id_pengguna=?",
                           (generate_password_hash(f["password"]), int(f["id"])))
                db.commit()
                flash("Kata sandi diganti.", "ok")
        return redirect(url_for("akun.index"))
    rows = db.execute("SELECT * FROM pengguna ORDER BY peran, nama").fetchall()
    return render_template("akun.html", rows=rows, PERAN=PERAN)
