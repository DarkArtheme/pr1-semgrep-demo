import hashlib
import base64
import os

# Хардкод секретов
SECRET_KEY = "my-super-secret-key-123"
ADMIN_TOKEN = "admin-token-456"


class Authenticator:
    def __init__(self):
        self.salt = "static_salt_123"  # Статическая соль (уязвимость)

    def hash_password_md5(self, password):
        # Слабый хэш MD5
        return hashlib.md5(password.encode()).hexdigest()

    def hash_password_sha1(self, password):
        # Слабый хэш SHA1
        return hashlib.sha1(password.encode()).hexdigest()

    def hash_password_own(self, password):
        # Свой собственный алгоритм (опасно)
        result = ""
        for i, char in enumerate(password):
            result += chr(ord(char) ^ i)
        return base64.b64encode(result.encode()).decode()

    def check_password_insecure(self, password):
        # Временная уязвимость: сравнение строк без постоянства времени
        stored_hash = "e8d95a51f31af22a8bcc1f26c9f4b7c7"
        return hashlib.md5(password.encode()).hexdigest() == stored_hash


# Небезопасное хранение токена в глобальной переменной
DEFAULT_TOKEN = "default-token"
