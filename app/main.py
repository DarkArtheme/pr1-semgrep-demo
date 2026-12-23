from hmac import compare_digest
from itertools import islice
import os
from pathlib import Path
import sqlite3

from flask import Flask, jsonify, render_template, request

from .database import Database


def create_app():
    app = Flask(__name__)
    # ИСПРАВЛЕНО (CWE-798). Нет запасного токена и неиспользуемого ключа сессий.
    token = os.environ["ADMIN_TOKEN"].strip().encode()
    if not token:
        raise ValueError("Нужен ADMIN_TOKEN")
    db = Database(os.getenv("DB_PATH", "users.db"))
    log_path = Path(os.getenv("LOG_FILE", "/var/log/app.log"))

    @app.before_request
    def require_admin():
        # ИСПРАВЛЕНО (CWE-306, CWE-639). Открыта только главная страница.
        if request.endpoint in (None, "index"):
            return None
        supplied = request.headers.get("X-Admin-Token", "").encode()
        if not compare_digest(supplied, token):
            app.logger.warning("Отказ в доступе к %s", request.endpoint)
            return jsonify(error="Доступ запрещён"), 403
        app.logger.info("Разрешён доступ к %s", request.endpoint)
        return None

    @app.get("/")
    def index():
        return render_template("index.html", user=request.args.get("user", "Guest"))

    @app.get("/search")
    def search():
        # ИСПРАВЛЕНО (CWE-88). Буквальный поиск без запуска grep.
        query = request.args.get("q", "")
        if not 1 <= len(query) <= 128:
            return jsonify(error="Проверьте длину запроса"), 400
        try:
            with log_path.open(encoding="utf-8", errors="replace") as log:
                matches = (line[:500] for line in log if query in line)
                return jsonify(result=list(islice(matches, 50)))
        except OSError:
            return jsonify(error="Журнал недоступен"), 503

    @app.get("/api/user/<int:user_id>")
    def get_user(user_id):
        try:
            row = db.get_user_by_id(user_id)
        except sqlite3.Error:
            return jsonify(error="База недоступна"), 503
        if row is None:
            return jsonify(error="Нет записи"), 404
        return jsonify(id=row[0], name=row[1])

    # ИСПРАВЛЕНО (CWE-95). Маршрут /api/exec удалён, вычисление кода не требуется.
    @app.get("/admin")
    def admin_panel():
        return jsonify(role="admin")

    return app


if __name__ == "__main__":
    # ИСПРАВЛЕНО (CWE-489, CWE-668). Запуск только на локальном интерфейсе.
    create_app().run(host="127.0.0.1", debug=False)
