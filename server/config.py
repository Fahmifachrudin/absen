import mysql.connector

DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "",
    "database": "d_absen"
}

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    with open('../database/schema.sql', 'r') as f:
        for stmt in f.read().split(';'):
            stmt = stmt.strip()
            if stmt:
                cursor.execute(stmt)
    conn.commit()
    cursor.close()
    conn.close()
    print("Database initialized!")
