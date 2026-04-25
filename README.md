# 🎓 D-ABSEN — Distributed Attendance System

Sistem absensi mahasiswa berbasis distributed system dengan QR Code,
failover otomatis, dan replikasi database real-time.

---

## 🖥️ Arsitektur

```
[Mahasiswa / Dosen]
        |
   [ HAProxy :80 ]  ← Load Balancer + Failover
   /              \
[VM1 Flask:5000]  [VM2 Flask:5000]  ← Primary & Backup
        \              /
     [MySQL Replikasi]
```

---

## 🚀 Cara Install & Jalankan

### 1. Clone / Extract project
```bash
cd d-absen/server
```

### 2. Install dependencies Python
```bash
pip install -r requirements.txt
```

### 3. Setup Database MySQL
```bash
mysql -u root -p < ../database/schema.sql
```

### 4. Edit konfigurasi database
Edit file `config.py`, sesuaikan:
```python
DB_CONFIG = {
    "host":     "localhost",      # ganti IP server
    "user":     "root",
    "password": "password123",    # ganti password MySQL kamu
    "database": "d_absen"
}
```

### 5. Jalankan Flask server
```bash
python app.py
```
Akses di: http://localhost:5000

### 6. Jalankan Heartbeat Monitor (opsional, di VM terpisah)
```bash
python heartbeat.py &
```

---

## 🔐 Login Default

| Role  | Username | Password  |
|-------|----------|-----------|
| Admin | admin    | admin123  |
| Dosen | dosen1   | dosen123  |

---

## 📋 Alur Penggunaan

1. **Admin** login → input data mahasiswa (NIM, Nama, Kelas)
2. **Dosen** login → klik "Buat Sesi Absensi" → QR Code muncul
3. **Dosen** tampilkan QR di proyektor
4. **Mahasiswa** scan QR pakai HP → terbuka halaman web → input NIM → klik Hadir
5. **Dosen** lihat rekap kehadiran real-time

---

## 🔧 Setup HAProxy (Load Balancer)

```bash
sudo apt install haproxy
sudo cp haproxy/haproxy.cfg /etc/haproxy/haproxy.cfg
sudo systemctl restart haproxy
```

Akses stats: http://IP_VM:8080/haproxy-stats (admin/admin123)

---

## 📁 Struktur Folder

```
d-absen/
├── server/
│   ├── app.py              # Main Flask application
│   ├── config.py           # Konfigurasi database
│   ├── heartbeat.py        # Monitor failover
│   ├── requirements.txt    # Dependensi Python
│   ├── routes/
│   │   ├── admin.py        # Route admin & login
│   │   ├── dosen.py        # Route dosen & QR
│   │   └── absensi.py      # Route scan & record
│   ├── templates/          # HTML halaman web
│   └── static/             # CSS & aset
├── haproxy/
│   └── haproxy.cfg         # Konfigurasi load balancer
└── database/
    └── schema.sql          # Struktur tabel database
```
