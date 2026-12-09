"""Titik masuk aplikasi.

  python run.py          -> hanya bisa dibuka di komputer ini (127.0.0.1)
  python run.py --lan    -> bisa dibuka dari HP/perangkat lain di Wi-Fi yang sama
"""
import argparse
import socket

from app import create_app
from config import Config

app = create_app()


def ip_lokal():
    """Alamat IP komputer di jaringan (Wi-Fi/LAN). Tidak mengirim data apa pun."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Jalankan LacakKirim")
    ap.add_argument("--lan", action="store_true", help="izinkan akses dari HP/perangkat lain di jaringan yang sama")
    ap.add_argument("--port", type=int, default=5000)
    a = ap.parse_args()
    if a.lan:
        print("\n" + "=" * 58)
        print(" Mode HP aktif. Buka alamat ini di browser HP Anda")
        print(" (HP harus tersambung ke Wi-Fi yang SAMA dengan komputer):")
        print(f"\n     http://{ip_lokal()}:{a.port}\n")
        print(" Debug dimatikan demi keamanan. Hentikan dengan Ctrl + C.")
        print("=" * 58 + "\n")
        app.run(host="0.0.0.0", port=a.port, debug=False)
    else:
        app.run(port=a.port, debug=Config.DEBUG)
