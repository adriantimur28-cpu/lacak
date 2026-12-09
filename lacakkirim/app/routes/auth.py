"""Login dan logout."""
from urllib.parse import urlparse

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from ..db import get_db

bp = Blueprint("auth", __name__)


def _tujuan_aman(url):
    """Hanya izinkan pengalihan ke path internal (cegah open redirect)."""
    if not url:
        return False
    p = urlparse(url)
    return not p.scheme and not p.netloc and url.startswith("/") and not url.startswith("//")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        hp = request.form.get("no_telepon", "").strip()
        pw = request.form.get("password", "")
        u = get_db().execute("SELECT * FROM pengguna WHERE no_telepon=? AND aktif=1", (hp,)).fetchone()
        if u and check_password_hash(u["password_hash"], pw):
            session.clear()
            session.update(uid=u["id_pengguna"], nama=u["nama"], peran=u["peran"])
            tujuan = request.args.get("next")
            return redirect(tujuan if _tujuan_aman(tujuan) else url_for("dashboard.index"))
        flash("Nomor telepon atau kata sandi salah.", "err")
    return render_template("login.html")


@bp.route("/keluar")
def keluar():
    session.clear()
    return redirect(url_for("auth.login"))
