-- ================================================
-- D-ABSEN: Distributed Attendance System
-- Schema Database
-- ================================================

CREATE DATABASE IF NOT EXISTS d_absen;
USE d_absen;

-- Tabel Users (Dosen & Admin)
CREATE TABLE IF NOT EXISTS users (
    id         INT PRIMARY KEY AUTO_INCREMENT,
    username   VARCHAR(50) UNIQUE NOT NULL,
    password   VARCHAR(255) NOT NULL,  -- MD5 hash
    nama       VARCHAR(100),
    role       ENUM('admin','dosen') DEFAULT 'dosen',
    created_at DATETIME DEFAULT NOW()
);

-- Default user admin (password: admin123)
INSERT IGNORE INTO users (username, password, nama, role)
VALUES ('admin', MD5('admin123'), 'Administrator', 'admin');

-- Default user dosen (password: dosen123)
INSERT IGNORE INTO users (username, password, nama, role)
VALUES ('dosen1', MD5('dosen123'), 'Bapak Turmudi', 'dosen');

-- Tabel Mahasiswa
CREATE TABLE IF NOT EXISTS mahasiswa (
    id         INT PRIMARY KEY AUTO_INCREMENT,
    nim        VARCHAR(20) UNIQUE NOT NULL,
    nama       VARCHAR(100) NOT NULL,
    kelas      VARCHAR(20),
    foto       VARCHAR(255),
    created_at DATETIME DEFAULT NOW()
);

-- Sample data mahasiswa
INSERT IGNORE INTO mahasiswa (nim, nama, kelas) VALUES
('2021001', 'Andi Prasetyo',    'TI-3A'),
('2021002', 'Budi Santoso',     'TI-3A'),
('2021003', 'Citra Dewi',       'TI-3A'),
('2021004', 'Dian Permata',     'TI-3A'),
('2021005', 'Eko Widodo',       'TI-3A');

-- Tabel Sesi Absensi (dibuat dosen tiap pertemuan)
CREATE TABLE IF NOT EXISTS sesi_absensi (
    id          INT PRIMARY KEY AUTO_INCREMENT,
    mata_kuliah VARCHAR(100) NOT NULL,
    tanggal     DATE NOT NULL,
    jam_mulai   TIME,
    jam_selesai TIME,
    qr_token    VARCHAR(100) UNIQUE NOT NULL,
    expired_at  DATETIME NOT NULL,
    created_by  INT REFERENCES users(id),
    created_at  DATETIME DEFAULT NOW()
);

-- Tabel Record Absensi
CREATE TABLE IF NOT EXISTS absensi (
    id         INT PRIMARY KEY AUTO_INCREMENT,
    sesi_id    INT NOT NULL REFERENCES sesi_absensi(id),
    nim        VARCHAR(20) NOT NULL REFERENCES mahasiswa(nim),
    waktu_scan DATETIME DEFAULT NOW(),
    status     ENUM('Hadir','Terlambat','Tidak Hadir') DEFAULT 'Hadir',
    UNIQUE KEY unique_absen (sesi_id, nim)  -- 1 mahasiswa hanya bisa absen 1x per sesi
);
