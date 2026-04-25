"""
heartbeat.py — Monitor server primary, auto-switch ke backup jika down
Jalankan di background: python heartbeat.py &
"""

import requests
import time
import os
import logging
from datetime import datetime

PRIMARY_URL = "http://192.168.1.10:5000/health"
BACKUP_URL  = "http://192.168.1.11:5000/health"
CHECK_INTERVAL = 5   # detik
LOG_FILE = "heartbeat.log"

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def cek_server(url, timeout=3):
    try:
        r = requests.get(url, timeout=timeout)
        return r.status_code == 200
    except:
        return False

def log(msg, level="info"):
    print(f"[{datetime.now().strftime('%H:%M:%S')}] {msg}")
    if level == "info":
        logging.info(msg)
    elif level == "warning":
        logging.warning(msg)
    elif level == "error":
        logging.error(msg)

primary_down = False

log("🚀 Heartbeat monitor dimulai...")

while True:
    primary_ok = cek_server(PRIMARY_URL)
    backup_ok  = cek_server(BACKUP_URL)

    if primary_ok:
        if primary_down:
            log("✅ Primary server KEMBALI ONLINE! Traffic dialihkan balik ke primary.", "info")
            primary_down = False
        else:
            log("💚 Primary server OK")
    else:
        if not primary_down:
            log("🔴 PRIMARY SERVER DOWN! Mengalihkan traffic ke backup server...", "warning")
            primary_down = True

        if backup_ok:
            log("🟡 Backup server aktif & melayani request.", "info")
        else:
            log("🚨 KEDUA SERVER DOWN! Sistem tidak dapat diakses!", "error")

    time.sleep(CHECK_INTERVAL)
