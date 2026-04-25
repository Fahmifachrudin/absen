from flask import Blueprint, render_template, request, session, redirect
from config import get_db
from datetime import datetime, timedelta

absensi_bp = Blueprint('absensi', __name__)

@absensi_bp.route('/scan/<token>', methods=['GET', 'POST'])
def scan(token):
    conn = get_db()
    cursor = conn.cursor(dictionary=True)

    # Ambil data sesi
    cursor.execute("SELECT * FROM sesi_absensi WHERE qr_token=%s", (token,))
    sesi = cursor.fetchone()

    if not sesi:
        cursor.close(); conn.close()
        return render_template('error.html', pesan="QR Code tidak valid!"), 404

    # Cek expired
    if datetime.now() > sesi['expired_at']:
        cursor.close(); conn.close()
        return render_template('error.html', pesan="QR Code sudah expired! Minta dosen generate ulang."), 400

    if request.method == 'POST':
        nim = request.form['nim'].strip()

        # Cek mahasiswa terdaftar
        cursor.execute("SELECT * FROM mahasiswa WHERE nim=%s", (nim,))
        mhs = cursor.fetchone()
        if not mhs:
            cursor.close(); conn.close()
            return render_template('scan.html', sesi=sesi, token=token,
                                   error="NIM tidak terdaftar! Hubungi admin.")

        # Cek sudah absen
        cursor.execute("SELECT * FROM absensi WHERE sesi_id=%s AND nim=%s", (sesi['id'], nim))
        sudah = cursor.fetchone()
        if sudah:
            cursor.close(); conn.close()
            return render_template('scan.html', sesi=sesi, token=token,
                                   error=f"Kamu ({mhs['nama']}) sudah tercatat hadir!")

        # Tentukan status (hadir / terlambat)
        # Fix: MySQL timedelta -> time conversion
        jam_mulai = sesi['jam_mulai']
        if isinstance(jam_mulai, timedelta):
            jam_mulai = (datetime.min + jam_mulai).time()

        try:
            waktu_mulai = datetime.combine(sesi['tanggal'], jam_mulai)
            selisih = (datetime.now() - waktu_mulai).seconds // 60
            status = 'Terlambat' if selisih > 15 else 'Hadir'
        except Exception:
            status = 'Hadir'

        # Simpan absensi
        cursor.execute("""
            INSERT INTO absensi (sesi_id, nim, waktu_scan, status)
            VALUES (%s, %s, NOW(), %s)
        """, (sesi['id'], nim, status))
        conn.commit()
        cursor.close(); conn.close()

        return render_template('sukses.html', nama=mhs['nama'],
                               kelas=mhs['kelas'], status=status,
                               matkul=sesi['mata_kuliah'])

    cursor.close(); conn.close()
    return render_template('scan.html', sesi=sesi, token=token)