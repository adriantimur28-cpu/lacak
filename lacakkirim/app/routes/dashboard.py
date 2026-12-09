"""Dashboard: ringkasan untuk admin/manajer, daftar tugas untuk kurir."""
from flask import Blueprint, render_template, session

from ..auth import login_required
from ..db import get_db
from ..utils import terlambat

bp = Blueprint("dashboard", __name__)


@bp.route("/dashboard")
@login_required()
def index():
    db = get_db()
    if session["peran"] == "kurir":
        daftar = db.execute("SELECT * FROM pengiriman WHERE id_kurir=? ORDER BY tgl_dibuat DESC",
                            (session["uid"],)).fetchall()
        return render_template("dashboard_kurir.html", daftar=daftar)

    total = db.execute("SELECT COUNT(*) FROM pengiriman").fetchone()[0]
    per_status = {r["status_terakhir"]: r["n"] for r in
                  db.execute("SELECT status_terakhir, COUNT(*) n FROM pengiriman GROUP BY status_terakhir")}
    semua = db.execute("""SELECT p.*, u.nama AS kurir FROM pengiriman p
                          LEFT JOIN pengguna u ON u.id_pengguna=p.id_kurir
                          ORDER BY p.tgl_dibuat DESC""").fetchall()
    tertunda = [r for r in semua if terlambat(r)]
    ringkas = dict(total=total,
                   jalan=per_status.get("Dalam Perjalanan", 0) + per_status.get("Tiba di Hub", 0),
                   kirim=per_status.get("Terkirim", 0), telat=len(tertunda))
    return render_template("dashboard.html", r=ringkas, terbaru=semua[:8], tertunda=tertunda)
