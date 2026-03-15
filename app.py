from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'sql_secret_key_777'
DB_NAME = 'database.db'

# --- ЛОГИКА SQL ---

def init_db():
    """Создает таблицу пользователей, если её еще нет."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    ''')
    conn.commit()
    conn.close()

def query_db(query, args=(), one=False):
    """Удобная функция для запросов к БД."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Чтобы обращаться к полям по именам
    cursor = conn.cursor()
    cursor.execute(query, args)
    rv = cursor.fetchall()
    conn.commit()
    conn.close()
    return (rv[0] if rv else None) if one else rv

# Инициализируем БД при запуске
init_db()

# --- МАРШРУТЫ ---

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    try:
        # SQL-запрос на вставку нового пользователя
        query_db('INSERT INTO users (username, password) VALUES (?, ?)', 
                 (username, password))
        return jsonify({"success": True})
    except sqlite3.IntegrityError:
        # Сработает, если username уже существует (т.к. он UNIQUE)
        return jsonify({"success": False, "message": "Логин уже занят"}), 400

@app.route('/login', methods=['POST'])
def login():
    data = request.json
    # SQL-запрос на поиск пользователя
    user = query_db('SELECT * FROM users WHERE username = ? AND password = ?', 
                    (data['username'], data['password']), one=True)
    
    if user:
        session['user'] = user['username']
        session['role'] = user['role']
        return jsonify({"success": True, "role": user['role']})
    
    return jsonify({"success": False, "message": "Неверный логин или пароль"}), 401

@app.route('/logout')
def logout():
    session.clear()
    return jsonify({"success": True})

if __name__ == '__main__':
    app.run(debug=True)
