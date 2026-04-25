from flask import Blueprint, render_template, request, redirect, session
from config import get_db
from datetime import datetime, timedelta
import uuid, qrcode, os
import socket

dosen_bp = Blueprint('dosen', __name__)

@dosen_bp.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sesi_absensi ORDER BY tanggal DESC LIMIT 10")
    sesi_list = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('dashboard.html', sesi_list=sesi_list, now=datetime.now())  

@dosen_bp.route('/buat-sesi', methods=['POST'])
def buat_sesi():
    if 'user' not in session:
        return redirect('/login')
    matkul    = request.form['mata_kuliah']
    durasi    = int(request.form.get('durasi', 10))  # menit
    token     = str(uuid.uuid4())
    expired   = datetime.now() + timedelta(minutes=durasi)
    tanggal   = datetime.now().date()
    jam_mulai = datetime.now().time()

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO sesi_absensi (mata_kuliah, tanggal, jam_mulai, qr_token, expired_at)
        VALUES (%s, %s, %s, %s, %s)
    """, (matkul, tanggal, jam_mulai, token, expired))
    conn.commit()

    # Generate QR Code
    ip = socket.gethostbyname(socket.gethostname())
    qr_url = f"http://{ip}:5000/scan/{token}"
    qr_img = qrcode.make(qr_url)
    qr_path = f"static/qr/{token}.png"
    os.makedirs("static/qr", exist_ok=True)
    qr_img.save(qr_path)

    cursor.close(); conn.close()
    return redirect(f'/sesi/{token}')

@dosen_bp.route('/sesi/<token>')
def lihat_sesi(token):
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sesi_absensi WHERE qr_token=%s", (token,))
    sesi = cursor.fetchone()
    cursor.execute("""
        SELECT m.nim, m.nama, m.kelas, a.waktu_scan, a.status
        FROM absensi a JOIN mahasiswa m ON a.nim = m.nim
        WHERE a.sesi_id = %s ORDER BY a.waktu_scan
    """, (sesi['id'],))
    hadir = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('sesi.html', sesi=sesi, hadir=hadir, token=token)

@dosen_bp.route('/rekap')
def rekap():
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.nim, m.nama, m.kelas,
               COUNT(a.id) as total_hadir
        FROM mahasiswa m
        LEFT JOIN absensi a ON m.nim = a.nim
        GROUP BY m.nim, m.nama, m.kelas
        ORDER BY m.kelas, m.nama
    """)
    data = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('rekap.html', data=data)
