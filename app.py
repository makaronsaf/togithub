from flask import Flask, render_template, request, jsonify, session
import sqlite3
import random
import time
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'signal_zoom_pro_key_2026'
DB_NAME = 'database.db'

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db_connection() as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL, 
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Operator', 
            reg_date TEXT NOT NULL)''')
    print("Database ready.")

init_db()

@app.route('/')
def index(): return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    u, p = data.get('username', '').strip(), data.get('password', '').strip()
    if not u or not p: return jsonify({"success": False, "message": "Заполните поля"}), 400
    try:
        conn = get_db_connection()
        conn.execute('INSERT INTO users (username, password, reg_date) VALUES (?, ?, ?)', 
                     (u, generate_password_hash(p), datetime.now().strftime("%d.%m.%Y")))
        conn.commit()
        return jsonify({"success": True})
    except: return jsonify({"success": False, "message": "Логин занят"}), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (data['username'],)).fetchone()
    if user and check_password_hash(user['password'], data['password']):
        session['user_id'] = user['id']
        return jsonify({"success": True, "username": user['username'], "role": user['role'], "reg_date": user['reg_date']})
    return jsonify({"success": False, "message": "Неверные данные"}), 401

@app.route('/scan', methods=['POST'])
def scan():
    time.sleep(1.2) 
    types = ["Sputnik-Alpha", "Relay-Beta", "Noise-Gamma", "Pulse-Delta"]
    return jsonify({
        "success": True, 
        "type": random.choice(types), 
        "power": random.randint(-95, -35), 
        "time": datetime.now().strftime("%H:%M:%S")
    })

@app.route('/logout')
def logout():
    session.clear()
    return jsonify({"success": True})

if __name__ == '__main__': app.run(debug=True)
