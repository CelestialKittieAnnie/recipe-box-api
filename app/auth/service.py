from datetime import datetime, timedelta, timezone
import os
import sqlite3

import jwt

from app.auth import data as auth_data
from auth import hash_password, verify_password


def register_user(payload: dict | None):
    data = payload or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return None, ({"error": "invalid_request", "message": "username is required"}, 400)
    if not isinstance(email, str) or not email.strip():
        return None, ({"error": "invalid_request", "message": "email is required"}, 400)
    if not isinstance(password, str) or not password:
        return None, ({"error": "invalid_request", "message": "password is required"}, 400)

    username = username.strip()
    email = email.strip().lower()
    password_hash = hash_password(password)

    try:
        user_id = auth_data.create_user(username, email, password_hash)
    except sqlite3.IntegrityError:
        return None, ({"error": "conflict", "message": "username or email already exists"}, 409)

    return {"id": user_id, "username": username, "email": email}, None


def login_user(payload: dict | None):
    data = payload or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return None, ({"error": "invalid_request"}, 400)

    user = auth_data.get_user_by_username(username)
    if user is None or not verify_password(user["password_hash"], password):
        return None, ({"error": "invalid_credentials", "message": "Invalid username or password"}, 401)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=1)
    token_payload = {
        "sub": str(user["id"]),
        "role": user["role"],
        "exp": int(expires_at.timestamp()),
        "iat": int(now.timestamp()),
    }
    token = jwt.encode(token_payload, os.environ["JWT_SECRET"], algorithm="HS256")
    return {"token": token}, None


def get_current_user_profile(user_id: int):
    user = auth_data.get_user_by_id(user_id)
    if user is None:
        return None, ({"error": "not_found", "message": "User not found"}, 404)
    return user, None
