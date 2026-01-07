from flask import Flask, jsonify, request
import psycopg2
import os
import socket
from datetime import datetime

app = Flask(__name__)

# Konfigurasi database dari environment variables
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'db'),
    'database': os.getenv('DB_NAME', 'webapp_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', 'postgres123')
}

def get_db_connection():
    """Membuat koneksi ke database"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"Error connecting to database: {e}")
        return None

@app.route('/')
def home():
    """Halaman utama"""
    hostname = socket.gethostname()
    return jsonify({
        'message': 'Selamat datang di Website Scalable!',
        'server': hostname,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/health')
def health():
    """Endpoint untuk health check"""
    return jsonify({'status': 'healthy'}), 200

@app.route('/visitors', methods=['GET', 'POST'])
def visitors():
    """Endpoint untuk mencatat dan melihat pengunjung"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor()
    hostname = socket.gethostname()
    
    if request.method == 'POST':
        # Mencatat pengunjung baru
        name = request.json.get('name', 'Anonymous')
        cursor.execute(
            'INSERT INTO visitors (name, visited_at, server) VALUES (%s, %s, %s)',
            (name, datetime.now(), hostname)
        )
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({'message': 'Visitor recorded', 'server': hostname}), 201
    
    else:
        # Menampilkan daftar pengunjung
        cursor.execute('SELECT id, name, visited_at, server FROM visitors ORDER BY visited_at DESC LIMIT 10')
        visitors = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify({
            'visitors': [
                {
                    'id': v[0],
                    'name': v[1],
                    'visited_at': v[2].isoformat(),
                    'server': v[3]
                } for v in visitors
            ],
            'served_by': hostname
        })

@app.route('/stats')
def stats():
    """Endpoint untuk melihat statistik"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM visitors')
    total = cursor.fetchone()[0]
    
    cursor.execute('SELECT server, COUNT(*) FROM visitors GROUP BY server')
    by_server = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return jsonify({
        'total_visitors': total,
        'by_server': {server: count for server, count in by_server},
        'current_server': socket.gethostname()
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)