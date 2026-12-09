# Membuat LacakKirim bisa dicoba semua orang

Pilih salah satu. Untuk tugas kuliah, **Opsi A** paling praktis (link tetap, tanpa komputer menyala).

## Opsi A - Hosting gratis di Render (link publik tetap)
1. Buat akun di https://github.com, lalu buat repository baru dan unggah **isi folder `lacakkirim`**
   (file `wsgi.py`, `render.yaml`, `requirements.txt`, folder `app`, dst. harus berada di akar repository).
2. Buat akun di https://render.com (login dengan GitHub).
3. Klik **New +** -> **Blueprint** -> pilih repository tadi -> **Apply**.
   (`render.yaml` sudah mengatur semuanya.) Tunggu build selesai beberapa menit.
4. Render memberi alamat seperti `https://lacakkirim-xxxx.onrender.com`. Bagikan alamat itu.
   Pelanggan cukup membuka `/lacak` dan memasukkan resi contoh LK-0001.

Batasan paket gratis Render (dari dokumentasi Render):
- Server tidur setelah 15 menit tanpa kunjungan; kunjungan pertama berikutnya butuh sekitar 1 menit.
- Penyimpanan file bersifat sementara: **database dan foto bukti hilang** saat restart/tidur/deploy ulang.
  Karena itu `SEED_CONTOH=1` mengisi lagi 3 pengiriman contoh dan akun demo otomatis.
- Cocok untuk demo, **bukan** untuk data sungguhan. Untuk data permanen: paket berbayar + disk, atau database Postgres.
Tips: buka alamatnya 1-2 menit sebelum presentasi agar server sudah bangun.

## Opsi B - Link sementara dari laptop Anda (tanpa hosting)
Aplikasi tetap berjalan di laptop; orang lain membuka lewat link internet sementara.
```
pip install -r requirements.txt
python run.py            # terminal 1
```
Terminal 2 (pilih salah satu; perlu memasang alatnya lebih dulu):
```
cloudflared tunnel --url http://127.0.0.1:5000
# atau
ngrok http 5000
```
Alatnya menampilkan alamat `https://....` yang bisa dibuka siapa saja selama laptop dan terminal menyala.
Set `PUBLIC_URL` ke alamat itu agar tautan WhatsApp memakai alamat publik:
```
set PUBLIC_URL=https://alamat-anda      (Windows)
export PUBLIC_URL=https://alamat-anda   (Linux/macOS)
```

## Opsi C - Satu Wi-Fi (kelas/ruangan)
`python run.py --lan` lalu buka alamat IP yang tampil dari HP/laptop lain (lihat README).

## Keamanan untuk demo publik
- `DEMO_LOGIN=1` menampilkan akun demo di halaman login, jadi siapa pun dapat masuk sebagai admin dan mengubah data demo.
  Itu wajar untuk percobaan; data akan kembali ke contoh saat server restart.
- Untuk pemakaian sungguhan: `DEMO_LOGIN=0`, ganti semua kata sandi akun demo di menu Akun, isi `SECRET_KEY` sendiri,
  `FLASK_DEBUG=0`, dan gunakan database yang permanen.
