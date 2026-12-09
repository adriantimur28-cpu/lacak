"""Pengelolaan pengiriman: daftar, tambah, detail, ubah, hapus, status, surat jalan, bukti foto, estimasi."""
import os
from datetime import datetime, timedelta

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect, render_template,
                   request, send_from_directory, session, url_for)
from werkzeug.utils import secure_filename

from ..auth import login_required
from ..constants import FORMAT_FOTO, STATUS_LIST
from ..db import get_db
from ..lokasi import LAYANAN, hitung_estimasi, kota_per_pulau
from ..whatsapp import hanya_lokal, normalisasi_hp, tautan_wa
from ..utils import (FORMAT_WAKTU, buat_resi, format_tanggal, info_estimasi, progres,
                     sekarang, terlambat)

bp = Blueprint("pengiriman", __name__, url_prefix="/pengiriman")

SQL_DENGAN_KURIR = """SELECT p.*, u.nama AS kurir FROM pengiriman p
                      LEFT JOIN pengguna u ON u.id_pengguna=p.id_kurir"""


def kurir_aktif():
    return get_db().execute("SELECT * FROM pengguna WHERE peran='kurir' AND aktif=1 ORDER BY nama").fetchall()


def ambil_pengiriman(resi):
    d = get_db().execute(SQL_DENGAN_KURIR + " WHERE no_resi=?", (resi,)).fetchone()
    if not d:
        abort(404)
    return d


def tampil_form(d, baru, resi=None, dibuat=""):
    return render_template("pengiriman_form.html", d=d, kurir=kurir_aktif(), baru=baru, resi=resi,
                           kota=kota_per_pulau(), layanan_list=LAYANAN, dibuat=dibuat)


def baca_form(f):
    """Validasi form tambah/ubah. Kembalikan (data, None) atau (None, pesan_galat)."""
    wajib = ["nama_pengirim", "nama_penerima", "alamat_tujuan", "deskripsi_barang"]
    if not all(f.get(k, "").strip() for k in wajib):
        return None, "Semua kolom bertanda * wajib diisi."
    try:
        berat = float(f.get("berat_kg") or 0)
        if berat < 0:
            raise ValueError
    except ValueError:
        return None, "Berat harus berupa angka nol atau lebih."
    asal, tujuan, layanan = f.get("kota_asal", ""), f.get("kota_tujuan", ""), f.get("layanan", "Reguler")
    est = hitung_estimasi(asal, tujuan, layanan)
    if est is None:
        return None, "Pilih kota asal, kota tujuan, dan layanan yang valid."
    hp_mentah = f.get("no_hp_penerima", "").strip()
    hp = normalisasi_hp(hp_mentah) if hp_mentah else None
    if hp_mentah and not hp:
        return None, "Nomor HP penerima tidak valid (contoh: 081234567890)."
    return dict(no_hp=hp, nama_pengirim=f["nama_pengirim"].strip(), nama_penerima=f["nama_penerima"].strip(),
                alamat_tujuan=f["alamat_tujuan"].strip(), deskripsi_barang=f["deskripsi_barang"].strip(),
                berat=berat, id_kurir=f.get("id_kurir") or None, kota_asal=asal, kota_tujuan=tujuan,
                layanan=layanan, jarak_km=est[0], estimasi_hari=est[1]), None


# ------------------------------------------------------------------ estimasi (dipakai form lewat JavaScript)
@bp.route("/estimasi")
@login_required("admin")
def estimasi():
    est = hitung_estimasi(request.args.get("asal", ""), request.args.get("tujuan", ""),
                          request.args.get("layanan", ""))
    if est is None:
        return jsonify(ok=False)
    try:
        mulai = datetime.strptime(request.args.get("dibuat", ""), FORMAT_WAKTU)
    except ValueError:
        mulai = datetime.now()
    return jsonify(ok=True, jarak_km=est[0], hari=est[1],
                   tiba=format_tanggal(mulai + timedelta(days=est[1])))


# ------------------------------------------------------------------ daftar & CRUD
@bp.route("/")
@login_required("admin", "manajer")
def daftar():
    q = request.args.get("q", "").strip()
    st = request.args.get("status", "")
    sql = SQL_DENGAN_KURIR + " WHERE 1=1"
    args = []
    if q:
        sql += " AND (p.no_resi LIKE ? OR p.nama_penerima LIKE ? OR p.nama_pengirim LIKE ?)"
        args += [f"%{q}%"] * 3
    if st:
        sql += " AND p.status_terakhir=?"
        args.append(st)
    db = get_db()
    rows = db.execute(sql + " ORDER BY p.tgl_dibuat DESC", args).fetchall()
    hitung = {r["status_terakhir"]: r["n"] for r in
              db.execute("SELECT status_terakhir, COUNT(*) n FROM pengiriman GROUP BY status_terakhir")}
    return render_template("pengiriman_daftar.html", rows=rows, q=q, st=st, hitung=hitung,
                           total=sum(hitung.values()))


@bp.route("/baru", methods=["GET", "POST"])
@login_required("admin")
def baru():
    if request.method == "POST":
        f = request.form
        data, galat = baca_form(f)
        if galat:
            flash(galat, "err")
            return tampil_form(f, True)
        db = get_db()
        resi = buat_resi(db)
        db.execute("""INSERT INTO pengiriman (no_resi,nama_pengirim,nama_penerima,alamat_tujuan,
                      deskripsi_barang,berat_kg,id_kurir,status_terakhir,tgl_dibuat,
                      kota_asal,kota_tujuan,layanan,jarak_km,estimasi_hari,no_hp_penerima)
                      VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                   (resi, data["nama_pengirim"], data["nama_penerima"], data["alamat_tujuan"],
                    data["deskripsi_barang"], data["berat"], data["id_kurir"], "Diterima", sekarang(),
                    data["kota_asal"], data["kota_tujuan"], data["layanan"], data["jarak_km"],
                    data["estimasi_hari"], data["no_hp"]))
        lokasi_awal = f.get("lokasi_awal", "").strip() or data["kota_asal"]
        db.execute("INSERT INTO status_pengiriman (no_resi,status,lokasi,catatan,waktu,id_pengguna) VALUES (?,?,?,?,?,?)",
                   (resi, "Diterima", lokasi_awal, "Pengiriman dibuat", sekarang(), session["uid"]))
        db.commit()
        flash(f"Pengiriman dibuat dengan nomor resi {resi}.", "ok")
        return redirect(url_for("pengiriman.detail", resi=resi))
    return tampil_form({}, True)


@bp.route("/<resi>")
@login_required()
def detail(resi):
    d = ambil_pengiriman(resi)
    if session["peran"] == "kurir" and d["id_kurir"] != session["uid"]:
        abort(403)
    db = get_db()
    riwayat = db.execute("""SELECT s.*, u.nama AS pencatat FROM status_pengiriman s
                            LEFT JOIN pengguna u ON u.id_pengguna=s.id_pengguna
                            WHERE no_resi=? ORDER BY waktu DESC, id_status DESC""", (resi,)).fetchall()
    bukti = db.execute("SELECT * FROM bukti_serah_terima WHERE no_resi=?", (resi,)).fetchone()
    return render_template("pengiriman_detail.html", d=d, riwayat=riwayat, bukti=bukti,
                           telat=terlambat(d), est=info_estimasi(d),
                           persen=progres(riwayat, d["status_terakhir"]),
                           wa=tautan_wa(d, info_estimasi(d)), lokal_saja=hanya_lokal())


@bp.route("/<resi>/ubah", methods=["GET", "POST"])
@login_required("admin")
def ubah(resi):
    d = ambil_pengiriman(resi)
    if request.method == "POST":
        f = request.form
        data, galat = baca_form(f)
        if galat:
            flash(galat, "err")
            return tampil_form(f, False, resi, d["tgl_dibuat"])
        db = get_db()
        db.execute("""UPDATE pengiriman SET nama_pengirim=?,nama_penerima=?,alamat_tujuan=?,
                      deskripsi_barang=?,berat_kg=?,id_kurir=?,kota_asal=?,kota_tujuan=?,
                      layanan=?,jarak_km=?,estimasi_hari=?,no_hp_penerima=? WHERE no_resi=?""",
                   (data["nama_pengirim"], data["nama_penerima"], data["alamat_tujuan"],
                    data["deskripsi_barang"], data["berat"], data["id_kurir"], data["kota_asal"],
                    data["kota_tujuan"], data["layanan"], data["jarak_km"], data["estimasi_hari"],
                    data["no_hp"], resi))
        db.commit()
        flash("Data pengiriman diperbarui.", "ok")
        return redirect(url_for("pengiriman.detail", resi=resi))
    return tampil_form(d, False, resi, d["tgl_dibuat"])


@bp.route("/<resi>/hapus", methods=["POST"])
@login_required("admin")
def hapus(resi):
    db = get_db()
    db.execute("DELETE FROM pengiriman WHERE no_resi=?", (resi,))
    db.commit()
    flash(f"Pengiriman {resi} dihapus.", "ok")
    return redirect(url_for("pengiriman.daftar"))


@bp.route("/<resi>/surat-jalan")
@login_required("admin", "manajer")
def surat_jalan(resi):
    d = ambil_pengiriman(resi)
    return render_template("surat_jalan.html", d=d, est=info_estimasi(d),
                           tgl=datetime.now().strftime("%d-%m-%Y"))


# ------------------------------------------------------------------ pembaruan status
def tampil_status(d):
    """Form pembaruan status + saran lokasi (kota tujuan, kota asal, lokasi terakhir)."""
    terakhir = get_db().execute("SELECT lokasi FROM status_pengiriman WHERE no_resi=? ORDER BY waktu DESC, id_status DESC LIMIT 1",
                                (d["no_resi"],)).fetchone()
    saran = []
    for k in (terakhir["lokasi"] if terakhir else None, d["kota_tujuan"], d["kota_asal"]):
        if k and k not in saran:
            saran.append(k)
    return render_template("status_form.html", d=d, est=info_estimasi(d), saran=saran)


@bp.route("/<resi>/status", methods=["GET", "POST"])
@login_required("admin", "kurir")
def ubah_status(resi):
    d = ambil_pengiriman(resi)
    if session["peran"] == "kurir" and d["id_kurir"] != session["uid"]:
        abort(403)
    if request.method == "POST":
        status = request.form.get("status")
        lokasi = request.form.get("lokasi", "").strip()
        catatan = request.form.get("catatan", "").strip()
        if status not in STATUS_LIST or not lokasi:
            flash("Pilih status dan isi lokasi.", "err")
            return tampil_status(d)
        if d["status_terakhir"] == "Terkirim":
            flash("Pengiriman ini sudah berstatus Terkirim dan tidak dapat diubah lagi.", "err")
            return redirect(url_for("pengiriman.detail", resi=resi))
        db = get_db()
        if status == "Terkirim":
            foto = request.files.get("foto")
            nama_aktual = request.form.get("nama_penerima_aktual", "").strip()
            if not nama_aktual and (not foto or not foto.filename):
                flash("Untuk status Terkirim, isi nama penerima atau unggah foto bukti.", "err")
                return tampil_status(d)
            berkas = None
            if foto and foto.filename:
                ext = os.path.splitext(foto.filename)[1].lower()
                if ext not in FORMAT_FOTO:
                    flash("Foto harus berformat JPG, PNG, atau WEBP.", "err")
                    return tampil_status(d)
                berkas = secure_filename(f"{resi}_{datetime.now():%Y%m%d%H%M%S}{ext}")
                foto.save(os.path.join(current_app.config["UPLOAD_DIR"], berkas))
            db.execute("INSERT INTO bukti_serah_terima (no_resi,nama_penerima_aktual,berkas_foto,waktu_serah) VALUES (?,?,?,?)",
                       (resi, nama_aktual, berkas, sekarang()))
        db.execute("INSERT INTO status_pengiriman (no_resi,status,lokasi,catatan,waktu,id_pengguna) VALUES (?,?,?,?,?,?)",
                   (resi, status, lokasi, catatan, sekarang(), session["uid"]))
        db.execute("UPDATE pengiriman SET status_terakhir=? WHERE no_resi=?", (status, resi))
        db.commit()
        flash(f"Status {resi} diperbarui menjadi {status}.", "ok")
        return redirect(url_for("pengiriman.detail", resi=resi))
    return tampil_status(d)


@bp.route("/foto/<nama>")
@login_required()
def berkas(nama):
    return send_from_directory(current_app.config["UPLOAD_DIR"], nama)
