"""Tautan 'Kirim ke WhatsApp' (memakai wa.me, tanpa API/biaya)."""
import ipaddress
from urllib.parse import quote, urlparse

from flask import current_app, request, url_for


def normalisasi_hp(teks):
    """'0812-3456-7890' / '+62 812...' -> '628123456789'. None bila tidak valid (hanya nomor Indonesia)."""
    angka = "".join(c for c in teks if c.isdigit())
    if angka.startswith("0"):
        angka = "62" + angka[1:]
    elif angka.startswith("8"):
        angka = "62" + angka
    return angka if angka.startswith("62") and 10 <= len(angka) <= 15 else None


def basis_url():
    """Alamat web yang dikirim ke pelanggan: PUBLIC_URL bila diatur, jika tidak alamat yang sedang dipakai."""
    publik = (current_app.config.get("PUBLIC_URL") or "").strip()
    return (publik or request.host_url).rstrip("/")


def hanya_lokal():
    """True bila alamat web hanya bisa dibuka dari jaringan yang sama (localhost / IP pribadi)."""
    if (current_app.config.get("PUBLIC_URL") or "").strip():
        return False
    host = urlparse(request.host_url).hostname or ""
    if host == "localhost":
        return True
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback
    except ValueError:
        return False


def link_lacak(resi):
    return basis_url() + url_for("publik.lacak", resi=resi)


def tautan_wa(d, est):
    """Alamat wa.me berisi pesan siap kirim. Bila nomor HP kosong, WhatsApp meminta memilih kontak."""
    baris = [f"Halo {d['nama_penerima']}, ini info paket Anda dari LacakKirim.",
             f"No. resi: {d['no_resi']}",
             f"Status: {d['status_terakhir']}"]
    if est and not est["selesai"]:
        baris.append(f"Estimasi tiba: ± {est['tiba']}")
    baris += ["Lacak paket di:", link_lacak(d["no_resi"])]
    return f"https://wa.me/{d['no_hp_penerima'] or ''}?text={quote(chr(10).join(baris), safe='')}"
