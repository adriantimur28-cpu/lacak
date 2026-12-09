"""Laporan pengiriman per periode."""
from flask import Blueprint, render_template, request

from ..auth import login_required
from ..constants import STATUS_LIST
from ..db import get_db
from ..utils import terlambat

bp = Blueprint("laporan", __name__, url_prefix="/laporan")


@bp.route("/")
@login_required("admin", "manajer")
def index():
    dari = request.args.get("dari", "")
    sampai = request.args.get("sampai", "")
    sql = """SELECT p.*, u.nama AS kurir FROM pengiriman p
             LEFT JOIN pengguna u ON u.id_pengguna=p.id_kurir WHERE 1=1"""
    args = []
    if dari:
        sql += " AND date(p.tgl_dibuat) >= date(?)"
        args.append(dari)
    if sampai:
        sql += " AND date(p.tgl_dibuat) <= date(?)"
        args.append(sampai)
    rows = get_db().execute(sql + " ORDER BY p.tgl_dibuat", args).fetchall()
    rekap = {s: 0 for s in STATUS_LIST}
    for r in rows:
        rekap[r["status_terakhir"]] += 1
    telat = [r["no_resi"] for r in rows if terlambat(r)]
    total_km = sum(r["jarak_km"] or 0 for r in rows)
    hari = [r["estimasi_hari"] for r in rows if r["estimasi_hari"]]
    rata_hari = round(sum(hari) / len(hari), 1) if hari else None
    return render_template("laporan.html", rows=rows, rekap=rekap, telat=telat, dari=dari, sampai=sampai,
                           total_km=total_km, rata_hari=rata_hari)
