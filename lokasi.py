"""Data kota, jarak, dan estimasi lama pengiriman.

Semua dihitung secara offline (tanpa API/internet):
  jarak  = jarak garis lurus (rumus Haversine) x FAKTOR_JALAN  -> perkiraan jarak jalan
  hari   = hari proses + ceil(jarak / km per hari) + hari tambahan bila beda pulau
Angka ini hanya ESTIMASI. Ubah LAYANAN_CFG di bawah untuk menyesuaikan dengan kondisi nyata.
"""
from collections import OrderedDict
from math import asin, ceil, cos, radians, sin, sqrt

# nama kota: (lintang, bujur, pulau)
KOTA = {
    # Jawa
    "Jakarta": (-6.2088, 106.8456, "Jawa"),
    "Bekasi": (-6.2383, 106.9756, "Jawa"),
    "Tangerang": (-6.1783, 106.6319, "Jawa"),
    "Depok": (-6.4025, 106.7942, "Jawa"),
    "Bogor": (-6.5971, 106.8060, "Jawa"),
    "Bandung": (-6.9175, 107.6191, "Jawa"),
    "Cirebon": (-6.7063, 108.5570, "Jawa"),
    "Semarang": (-6.9667, 110.4167, "Jawa"),
    "Yogyakarta": (-7.7956, 110.3695, "Jawa"),
    "Surakarta": (-7.5755, 110.8243, "Jawa"),
    "Surabaya": (-7.2575, 112.7521, "Jawa"),
    "Malang": (-7.9666, 112.6326, "Jawa"),
    "Banyuwangi": (-8.2192, 114.3691, "Jawa"),
    # Sumatera
    "Banda Aceh": (5.5483, 95.3238, "Sumatera"),
    "Medan": (3.5952, 98.6722, "Sumatera"),
    "Padang": (-0.9471, 100.4172, "Sumatera"),
    "Pekanbaru": (0.5071, 101.4478, "Sumatera"),
    "Jambi": (-1.6101, 103.6131, "Sumatera"),
    "Palembang": (-2.9761, 104.7754, "Sumatera"),
    "Bengkulu": (-3.8004, 102.2655, "Sumatera"),
    "Bandar Lampung": (-5.4292, 105.2610, "Sumatera"),
    "Batam": (1.0456, 104.0305, "Batam"),
    # Bali & Nusa Tenggara
    "Denpasar": (-8.6705, 115.2126, "Bali"),
    "Mataram": (-8.5833, 116.1167, "Lombok"),
    "Kupang": (-10.1772, 123.6070, "Timor"),
    # Kalimantan
    "Pontianak": (-0.0263, 109.3425, "Kalimantan"),
    "Banjarmasin": (-3.3194, 114.5908, "Kalimantan"),
    "Balikpapan": (-1.2379, 116.8529, "Kalimantan"),
    "Samarinda": (-0.5022, 117.1536, "Kalimantan"),
    # Sulawesi
    "Makassar": (-5.1477, 119.4327, "Sulawesi"),
    "Manado": (1.4748, 124.8421, "Sulawesi"),
    "Palu": (-0.8917, 119.8707, "Sulawesi"),
    "Kendari": (-3.9985, 122.5130, "Sulawesi"),
    # Maluku & Papua
    "Ambon": (-3.6954, 128.1814, "Maluku"),
    "Jayapura": (-2.5337, 140.7181, "Papua"),
}

FAKTOR_JALAN = 1.25   # jalan tidak lurus: jarak garis lurus dikali angka ini
LAYANAN_CFG = {
    #            km ditempuh/hari, hari proses di gudang, tambahan hari bila menyeberang pulau
    "Reguler": dict(km_per_hari=350, proses=1, laut=2),
    "Express": dict(km_per_hari=700, proses=0, laut=1),
}
LAYANAN = list(LAYANAN_CFG)


def kota_per_pulau():
    """{'Jawa': ['Bandung', ...], ...} untuk pilihan dropdown (dikelompokkan)."""
    hasil = OrderedDict()
    for nama, (_, _, pulau) in KOTA.items():
        hasil.setdefault(pulau, []).append(nama)
    return OrderedDict((p, sorted(v)) for p, v in hasil.items())


def jarak_lurus(a, b):
    lat1, lon1, _ = KOTA[a]
    lat2, lon2, _ = KOTA[b]
    p1, p2 = radians(lat1), radians(lat2)
    h = sin((p2 - p1) / 2) ** 2 + cos(p1) * cos(p2) * sin(radians(lon2 - lon1) / 2) ** 2
    return 2 * 6371 * asin(sqrt(h))


def hitung_estimasi(asal, tujuan, layanan):
    """Kembalikan (jarak_km, estimasi_hari), atau None bila masukan tidak valid."""
    if asal not in KOTA or tujuan not in KOTA or layanan not in LAYANAN_CFG:
        return None
    c = LAYANAN_CFG[layanan]
    jarak = round(jarak_lurus(asal, tujuan) * FAKTOR_JALAN)
    hari = c["proses"] + ceil(jarak / c["km_per_hari"])
    if KOTA[asal][2] != KOTA[tujuan][2]:
        hari += c["laut"]
    return jarak, max(1, hari)
