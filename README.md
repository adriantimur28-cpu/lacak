# LacakKirim - Sistem Informasi Pelacakan Pengiriman
Kelompok 5 - Industri Logistik (Mata Kuliah Sistem Informasi di Industri)

Aplikasi web (Flask + SQLite): buat pengiriman, kurir memperbarui status, pelacakan paket
lewat nomor resi tanpa login, dashboard & laporan untuk manajer. Tampilan responsif untuk HP.

## Fitur
- Jarak antar kota dan **estimasi lama pengiriman** (hari + tanggal perkiraan tiba)
- Bilah rute visual: kota asal -> tujuan, posisi paket, sisa hari / keterlambatan
- Tampilan **HP**: menu di bawah layar, tabel berubah jadi kartu, tombol besar, kamera untuk foto bukti
- Tombol **Kirim ke WhatsApp**: membuka WhatsApp dengan pesan + link pelacakan yang sudah terisi
- Peran: admin, kurir, manajer. Laporan per periode, surat jalan cetak, kelola akun

---

## Menjalankan di komputer (terminal)

Syarat: Python 3.9+. Masuk ke folder `lacakkirim` (yang berisi `run.py`) lalu:

```powershell
# Windows
pip install -r requirements.txt
py run.py
```
```bash
# Linux / macOS
pip install -r requirements.txt
python3 run.py
```
Buka http://127.0.0.1:5000. Hentikan dengan `Ctrl + C`.
Pengguna Windows juga bisa klik dua kali **`jalankan.bat`**.

## Membuka dari HP

1. Sambungkan HP dan komputer ke **Wi-Fi yang sama**.
2. Di komputer jalankan mode HP:
   ```powershell
   py run.py --lan
   ```
   (atau klik dua kali **`jalankan_hp.bat`**)
3. Terminal menampilkan alamat, contoh `http://192.168.1.12:5000`. Ketik alamat itu di browser HP.
4. Saat pertama kali, Windows menampilkan peringatan Firewall: pilih **Allow access** (centang *Private networks*).
5. Login di HP seperti biasa. Tips: di Chrome HP pilih menu **Tambahkan ke layar utama** agar seperti aplikasi.

Jika HP tidak bisa membuka alamatnya:
- Pastikan benar-benar satu Wi-Fi (bukan Wi-Fi tamu / jaringan kampus yang memisahkan perangkat).
- Cek alamat IP dengan `ipconfig` (cari *IPv4 Address* pada adapter Wi-Fi).
- Alternatif: nyalakan hotspot HP, sambungkan komputer ke hotspot itu, jalankan `py run.py --lan` lagi.

Keamanan: mode `--lan` membuka aplikasi untuk semua perangkat di jaringan yang sama. Debug otomatis
dimatikan. **Ganti kata sandi akun demo** sebelum dipakai di jaringan umum.

---

## Akun demo (ganti sebelum dipakai sungguhan)
| Peran   | No. telepon  | Kata sandi |
|---------|--------------|------------|
| Admin   | 081000000001 | admin123   |
| Kurir   | 081000000002 | kurir123   |
| Manajer | 081000000004 | manajer123 |

## Alur uji
1. Login admin -> Tambah Pengiriman: pilih **kota asal, kota tujuan, layanan** (estimasi muncul otomatis), pilih kurir -> catat nomor resi.
2. Buka `/lacak` (tanpa login) -> masukkan nomor resi -> lihat bilah rute dan estimasi.
3. Login kurir -> Perbarui status; status Terkirim wajib nama penerima atau foto bukti.
4. Login manajer -> Dashboard dan Laporan (ada total jarak dan rata-rata estimasi).

---

## Kirim link ke WhatsApp

1. Isi **No. HP penerima** saat membuat pengiriman (opsional; boleh `0812...` atau `+62812...`).
2. Buka detail pengiriman -> tekan **💬 Kirim ke WhatsApp**.
3. WhatsApp terbuka dengan pesan siap kirim (nama, resi, status, estimasi tiba, link lacak). Tekan **Kirim** di WhatsApp.
   - Jika nomor HP kosong, WhatsApp akan meminta Anda memilih kontak.
   - Di HP membuka aplikasi WhatsApp; di komputer membuka WhatsApp Web / Desktop.
   - Pesan tidak terkirim otomatis: Anda tetap menekan tombol Kirim (tanpa API berbayar).

**Agar link bisa dibuka pelanggan di luar Wi-Fi Anda**, link harus memakai alamat publik, bukan `192.168...`.
Atur lewat environment variable `PUBLIC_URL`, misalnya dengan tunnel:
```powershell
# Terminal 1
$env:PUBLIC_URL="https://xxxx.trycloudflare.com"; $env:FLASK_DEBUG="0"; py run.py
# Terminal 2
cloudflared tunnel --url http://localhost:5000
```
Tanpa `PUBLIC_URL`, link memakai alamat yang sedang Anda buka, dan aplikasi menampilkan peringatan
bila alamat itu hanya lokal.

## Cara estimasi dihitung

Dihitung **offline** (tanpa internet/API) di `app/lokasi.py`:

```
jarak  = jarak garis lurus antar kota (rumus Haversine) x 1,25      -> perkiraan jarak jalan
hari   = hari proses + pembulatan ke atas (jarak / km per hari) + hari tambahan bila beda pulau
```

| Layanan | Km per hari | Hari proses gudang | Tambahan bila beda pulau |
|---------|------------:|-------------------:|-------------------------:|
| Reguler | 350 | 1 | +2 hari |
| Express | 700 | 0 | +1 hari |

Contoh: Jakarta-Surabaya = 828 km: Reguler 4 hari, Express 2 hari. Jakarta-Medan = 1.773 km: Reguler 9 hari, Express 4 hari.

- Ini **perkiraan**, bukan jarak rute sebenarnya. Untuk menyesuaikan, ubah `FAKTOR_JALAN` dan `LAYANAN_CFG` di `app/lokasi.py`.
- Menambah kota: tambahkan satu baris di dictionary `KOTA` (nama, lintang, bujur, pulau).
- Pengiriman dianggap **terlambat** bila umurnya melewati estimasinya.
- Estimasi dihitung dari tanggal pengiriman dibuat.

## Data lama
Database versi sebelumnya otomatis dimigrasi saat aplikasi dijalankan (kolom baru ditambahkan, data tetap).
Pengiriman lama belum punya kota/estimasi: tampil `-` dan bisa dilengkapi lewat tombol **Ubah**.
Untuk memakai data lama, salin `lacakkirim.db` ke folder `instance/` (dulu berada di samping `app.py`).

---

## Struktur proyek

```
lacakkirim/
├── run.py                  # python run.py  |  python run.py --lan (untuk HP)
├── jalankan.bat            # Windows: klik 2x untuk menjalankan
├── jalankan_hp.bat         # Windows: klik 2x, mode HP
├── config.py               # pengaturan (secret key, lokasi DB, batas unggah)
├── requirements.txt
├── instance/               # database SQLite (otomatis)
├── uploads/                # foto bukti serah terima
└── app/
    ├── __init__.py         # create_app()
    ├── constants.py        # status, peran, alur progres
    ├── lokasi.py           # daftar kota, jarak, estimasi
    ├── whatsapp.py         # tautan Kirim ke WhatsApp  (BARU)
    ├── db.py + schema.sql  # koneksi, tabel, migrasi kolom baru
    ├── auth.py             # kontrol akses per peran
    ├── utils.py            # resi, keterlambatan, estimasi, progres
    ├── routes/             # publik, auth, dashboard, pengiriman, laporan, akun
    ├── templates/          # HTML (+ _komponen.html: bilah rute)
    └── static/css, js      # style.css (responsif HP), form_pengiriman.js, ...
```

## Catatan sebelum dipakai sungguhan
- Ganti `SECRET_KEY` (environment variable) dan semua kata sandi demo.
- Gunakan server produksi (mis. `gunicorn "run:app"`), bukan server bawaan Flask.
- Belum ada perlindungan CSRF pada form; pertimbangkan Flask-WTF.
- Peta interaktif (Google Maps/Leaflet) tidak dipakai karena butuh internet; rute ditampilkan sebagai bilah progres.

---

## Perbaikan UX (versi ini)
- Stepper langkah pengiriman (Diterima -> Dikemas -> Dalam Perjalanan -> Tiba di Hub -> Terkirim) di halaman lacak dan detail
- Login: tombol Lihat/Sembunyi sandi dan isi otomatis akun demo (matikan dengan `DEMO_LOGIN=0`)
- Dashboard: sapaan, banner peringatan keterlambatan, kartu ringkasan yang bisa diklik, tampilan kosong yang informatif
- Daftar pengiriman: filter status dengan jumlah, pencarian, tombol hapus filter
- Kurir (HP): kartu tugas besar dengan tombol "Perbarui: <status berikutnya>", status berupa tombol pilihan, saran lokasi sekali ketuk, pratinjau foto, konfirmasi sebelum Terkirim
- Pesan sukses hilang otomatis, pesan galat bertahan; tombol simpan terkunci saat diproses
- Salin nomor resi / tautan pelacakan; tombol kembali di tiap halaman; ikon pada status (tidak hanya warna)
- Aksesibilitas: tautan lewati konten, fokus keyboard terlihat, label form, mengikuti prefers-reduced-motion

## Agar bisa dicoba semua orang
Lihat **DEPLOY.md** (hosting gratis Render, link sementara, atau satu Wi-Fi).
