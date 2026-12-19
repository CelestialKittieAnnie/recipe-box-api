from datetime import datetime, timedelta, timezone
import sqlite3

from flask import Blueprint, jsonify, request
import jwt

from app import JWT_SECRET
from app.db import get_db
from auth import hash_password, verify_password

auth_bp = Blueprint("auth", __name__)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    # basic validation
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "invalid_request", "message": "username is required"}), 400
    if not isinstance(email, str) or not email.strip():
        return jsonify({"error": "invalid_request", "message": "email is required"}), 400
    if not isinstance(password, str) or not password:
        return jsonify({"error": "invalid_request", "message": "password is required"}), 400

    username = username.strip()
    email = email.strip().lower()

    db = get_db()
    password_hash = hash_password(password)

    try:
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)",
            (username, email, password_hash),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "conflict",
            "message": "username or email already exists",
        }), 409

    return jsonify({
        "id": cur.lastrowid,
        "username": username,
        "email": email,
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    # Basic validation
    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "invalid_request"}), 400

    db = get_db()
    cur = db.execute(
        "SELECT id, username, email, password_hash, role FROM users WHERE username = ?",
        (username,),
    )
    row = cur.fetchone()

    # Unknown user OR wrong password → same generic 401
    if row is None or not verify_password(row["password_hash"], password):
        return jsonify({"error": "invalid_credentials", "message": "Invalid username or password"}), 401

    # Success: forge and return signed JWT
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=1)
    payload = {
        "sub": str(row["id"]),
        "role": row["role"],
        "exp": int(expires_at.timestamp()),
        "iat": int(now.timestamp()),
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm="HS256")
    return jsonify({"token": token}), 200
