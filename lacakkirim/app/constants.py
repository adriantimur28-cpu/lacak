"""Konstanta domain bisnis LacakKirim."""
STATUS_LIST = ["Diterima", "Dikemas", "Dalam Perjalanan", "Tiba di Hub",
               "Tertunda", "Terkirim"]
PERAN = ["admin", "kurir", "manajer"]
BATAS_TERLAMBAT_HARI = 3   # belum terkirim lebih dari ini = terlambat
FORMAT_FOTO = (".jpg", ".jpeg", ".png", ".webp")
# urutan normal perjalanan paket (untuk bilah progres). "Tertunda" tidak masuk alur.
ALUR_STATUS = ["Diterima", "Dikemas", "Dalam Perjalanan", "Tiba di Hub", "Terkirim"]
