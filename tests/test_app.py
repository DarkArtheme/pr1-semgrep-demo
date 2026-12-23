from contextlib import closing
import secrets
import sqlite3

import pytest

from app.auth import check_password, hash_password
from app.database import Database
from app.main import create_app


@pytest.fixture
def lab(tmp_path, monkeypatch):
    token = secrets.token_hex(24)
    db = tmp_path / "users.db"
    with closing(sqlite3.connect(db)) as conn:
        conn.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, note TEXT)")
        conn.executemany("INSERT INTO users VALUES (?, ?, ?)",
                         [(1, "O'Neil", "hidden"), (2, "Ada", "hidden")])
        conn.commit()
    log = tmp_path / "events.log"
    log.write_text("a.b\naxb\n-info\n", encoding="utf-8")
    monkeypatch.setenv("ADMIN_TOKEN", token)
    monkeypatch.setenv("DB_PATH", str(db))
    monkeypatch.setenv("LOG_FILE", str(log))
    app = create_app()
    assert not app.debug
    return app.test_client(), {"X-Admin-Token": token}, db, log


def test_no_default(monkeypatch):
    monkeypatch.delenv("ADMIN_TOKEN", raising=False)
    with pytest.raises(KeyError):
        create_app()
    monkeypatch.setenv("ADMIN_TOKEN", " ")
    with pytest.raises(ValueError):
        create_app()


def test_database(lab):
    db = Database(lab[2])
    assert db.get_user_by_name("O'Neil") == [(1, "O'Neil")]
    assert db.get_user_by_name("O") == []
    assert db.get_user_by_id(2) == (2, "Ada")


@pytest.mark.parametrize("route", ["/admin", "/api/user/1", "/search?q=a"])
def test_access(lab, route):
    client, headers, _, _ = lab
    assert client.get(route).status_code == 403
    assert client.get(route, headers={"X-Admin-Token": "invalid"}).status_code == 403
    assert client.get(route, headers=headers).status_code == 200


def test_user(lab):
    client, headers, db, _ = lab
    assert client.get("/api/user/1", headers=headers).json == {"id": 1, "name": "O'Neil"}
    assert client.get("/api/user/3", headers=headers).status_code == 404
    db.unlink()
    assert client.get("/api/user/1", headers=headers).status_code == 503
    assert not db.exists()


def test_search(lab):
    client, headers, _, log = lab
    def search(value):
        return client.get("/search", query_string={"q": value}, headers=headers)
    assert search("a.b").json == {"result": ["a.b\n"]}
    assert search("-info").json == {"result": ["-info\n"]}
    assert search("").status_code == search("x" * 129).status_code == 400
    log.unlink()
    assert search("a").status_code == 503


def test_template_and_removed_route(lab):
    client, headers, _, _ = lab
    res = client.get("/", query_string={"user": "<b>A</b>"})
    assert b"&lt;b&gt;A&lt;/b&gt;" in res.data
    assert client.get("/api/exec", headers=headers).status_code == 404


def test_password():
    value = secrets.token_hex(16)
    first = hash_password(value)
    assert first != hash_password(value)
    assert check_password(value, first)
    assert not check_password(value + "x", first)
    with pytest.raises(ValueError):
        hash_password("я" * 37)
