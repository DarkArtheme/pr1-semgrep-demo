from contextlib import closing
from pathlib import Path
import sqlite3


class Database:
    def __init__(self, path):
        # ИСПРАВЛЕНО. Явный путь и только чтение, без создания пустой БД.
        self.uri = Path(path).resolve().as_uri() + "?mode=ro"

    def get_user_by_name(self, name):
        # ИСПРАВЛЕНО (CWE-89). Значение передаётся отдельно от текста SQL.
        query = "SELECT id, name FROM users WHERE name = ?"
        with closing(sqlite3.connect(self.uri, uri=True)) as conn:
            return conn.execute(query, (name,)).fetchall()

    def get_user_by_id(self, user_id):
        # ИСПРАВЛЕНО (CWE-89). Только нужные поля. Метода произвольного SQL нет.
        query = "SELECT id, name FROM users WHERE id = ?"
        with closing(sqlite3.connect(self.uri, uri=True)) as conn:
            return conn.execute(query, (user_id,)).fetchone()
