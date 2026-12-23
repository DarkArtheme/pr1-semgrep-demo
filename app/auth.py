import bcrypt


def hash_password(password):
    # ИСПРАВЛЕНО (CWE-327). Новая соль для каждого пароля вместо MD5, SHA1 и XOR.
    raw = password.encode()
    if not 1 <= len(raw) <= 72:
        raise ValueError("Ожидается от 1 до 72 байт")
    return bcrypt.hashpw(raw, bcrypt.gensalt(rounds=12))


def check_password(password, stored_hash):
    # ИСПРАВЛЕНО (CWE-208). Проверка библиотекой без сравнения строк.
    raw = password.encode()
    return 1 <= len(raw) <= 72 and bcrypt.checkpw(raw, stored_hash)
