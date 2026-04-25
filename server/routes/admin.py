from flask import Blueprint, render_template, request, redirect, session
from config import get_db

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/')
def index():
    return redirect('/login')

@admin_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=MD5(%s)", (username, password))
        user = cursor.fetchone()
        cursor.close(); conn.close()
        if user:
            session['user'] = user
            return redirect('/dashboard')
        return render_template('login.html', error="Username/password salah!")
    return render_template('login.html')

@admin_bp.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@admin_bp.route('/mahasiswa', methods=['GET', 'POST'])
def mahasiswa():
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor(dictionary=True)
    if request.method == 'POST':
        nim   = request.form['nim']
        nama  = request.form['nama']
        kelas = request.form['kelas']
        cursor.execute("INSERT INTO mahasiswa (nim, nama, kelas) VALUES (%s,%s,%s)", (nim, nama, kelas))
        conn.commit()
    cursor.execute("SELECT * FROM mahasiswa ORDER BY kelas, nama")
    data = cursor.fetchall()
    cursor.close(); conn.close()
    return render_template('mahasiswa.html', mahasiswa=data)

@admin_bp.route('/mahasiswa/hapus/<nim>')
def hapus_mahasiswa(nim):
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mahasiswa WHERE nim=%s", (nim,))
    conn.commit()
    cursor.close(); conn.close()
    return redirect('/mahasiswa')
