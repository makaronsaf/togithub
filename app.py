from flask import Flask, render_template, request, jsonify, session
import sqlite3
import os
from datetime import datetime
# Инструменты для безопасного хеширования
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
# Секретный ключ для подписи сессий (нужен для logout и хранения входа)
app.secret_key = 'signal_project_secure_key_2026'
DB_NAME = 'database.db'

def get_db_connection():
    """Создает соединение с базой данных."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Позволяет обращаться к полям по именам
    return conn

def init_db():
    """Инициализирует таблицу пользователей в SQL."""
    with get_db_connection() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                reg_date TEXT NOT NULL
            )
        ''')
    print("База данных SQLite инициализирована.")

# Запускаем создание базы при старте сервера
init_db()

@app.route('/')
def index():
    """Отрисовка главного HTML-файла."""
    return render_template('index.html')

@app.route('/register', methods=['POST'])
def register():
    """Регистрация нового пользователя с хешированием пароля."""
    data = request.json
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    reg_date = datetime.now().strftime("%d.%m.%Y")

    if not username or not password:
        return jsonify({"success": False, "message": "Заполните все поля"}), 400

    # Хешируем пароль перед сохранением (Безопасность)
    hashed_pw = generate_password_hash(password)

    try:
        conn = get_db_connection()
        conn.execute(
            'INSERT INTO users (username, password, reg_date) VALUES (?, ?, ?)',
            (username, hashed_pw, reg_date)
        )
        conn.commit()
        conn.close()
        return jsonify({"success": True})
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "Этот логин уже занят"}), 400

@app.route('/login', methods=['POST'])
def login():
    """Авторизация: поиск пользователя и проверка хеша пароля."""
    data = request.json
    username = data.get('username')
    password = data.get('password')

    conn = get_db_connection()
    # Ищем пользователя только по логину
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()

    # Проверяем: существует ли пользователь и совпадает ли введенный пароль с хешем в БД
    if user and check_password_hash(user['password'], password):
        session['user_id'] = user['id']
        session['username'] = user['username']
        
        return jsonify({
            "success": True,
            "username": user['username'],
            "role": user['role'],
            "reg_date": user['reg_date']
        })
    
    return jsonify({"success": False, "message": "Неверный логин или пароль"}), 401

@app.route('/logout')
def logout():
    """Выход из системы и очистка сессии."""
    session.clear()
    return jsonify({"success": True})

if __name__ == '__main__':
    # debug=True позволяет серверу перезагружаться при изменении кода автоматически
    app.run(debug=True)
