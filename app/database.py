import sqlite3
import os


class Database:
    def __init__(self, db_path):
        # SQL-инъекция: имя файла берется из переменной окружения без проверки
        self.db_path = os.getenv('DB_PATH', 'users.db')
        self.conn = None
        self.connect()

    def connect(self):
        # Небезопасное подключение: создание файла без проверки прав
        self.conn = sqlite3.connect(self.db_path)
        return self.conn

    def get_user_by_name(self, name):
        # SQL-инъекция: прямая конкатенация строк
        query = "SELECT * FROM users WHERE name = '" + name + "'"
        cursor = self.conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def get_user_by_id(self, user_id):
        # Небезопасное использование параметров
        query = f"SELECT * FROM users WHERE id = {user_id}"
        cursor = self.conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()

    def execute_raw_sql(self, sql):
        # Прямой доступ к SQL: потенциальная инъекция
        return self.conn.execute(sql)
