from flask import Flask, request, render_template, jsonify
import subprocess
import pickle
import os
from database import Database
from auth import Authenticator

app = Flask(__name__)
db = Database('users.db')
auth = Authenticator()


@app.route('/')
def index():
    # Возможный XSS: отображение параметра без экранирования
    user = request.args.get('user', 'Guest')
    return render_template('index.html', user=user)


@app.route('/search')
def search():
    # Командная инъекция: выполнение системной команды
    query = request.args.get('q', '')
    result = subprocess.check_output(['grep', query, '/var/log/app.log'])
    return jsonify({'result': result.decode()})


@app.route('/api/user/<int:user_id>')
def get_user(user_id):
    # IDOR: проверка прав отсутствует
    user_data = db.get_user_by_id(user_id)
    return jsonify({'user': user_data})


@app.route('/api/exec')
def execute_code():
    # Небезопасное использование eval
    code = request.args.get('code', '')
    return jsonify({'result': eval(code)})  # RCE


@app.route('/admin')
def admin_panel():
    # Отсутствие аутентификации
    return render_template('admin.html')


if __name__ == '__main__':
    # Запуск с отладкой в продакшене (опасно)
    app.run(debug=True, host='0.0.0.0', port=5000)
