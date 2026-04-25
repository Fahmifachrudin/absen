from flask import Flask
from config import init_db
from routes.admin import admin_bp
from routes.dosen import dosen_bp
from routes.absensi import absensi_bp

app = Flask(__name__)
app.secret_key = "d-absen-secret-key"

# Register blueprints
app.register_blueprint(admin_bp)
app.register_blueprint(dosen_bp)
app.register_blueprint(absensi_bp)

# Health check endpoint (untuk failover monitoring)
@app.route('/health')
def health():
    return {"status": "ok", "server": "primary"}, 200

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
