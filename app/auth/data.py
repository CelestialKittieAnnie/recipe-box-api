import sqlite3

from app.db import get_db


def create_user(username: str, email: str, password_hash: str):
    db = get_db()
    cur = db.execute(
        "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
        (username, email, password_hash),
    )
    db.commit()
    return cur.lastrowid


def get_user_by_username(username: str):
    row = get_db().execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    return dict(row) if row is not None else None


def get_user_by_id(user_id: int):
    row = get_db().execute(
        "SELECT id, username, email, role FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()
    return dict(row) if row is not None else None
