from datetime import datetime, timedelta, timezone
import os

import jwt
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import User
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

    user = User(username=username, email=email, password_hash=password_hash)
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, ({"error": "conflict", "message": "username or email already exists"}, 409)

    return {"id": user.id, "username": user.username, "email": user.email}, None


def login_user(payload: dict | None):
    data = payload or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return None, ({"error": "invalid_request"}, 400)

    user = User.query.filter_by(username=username).first()
    if user is None or not verify_password(user.password_hash, password):
        return None, ({"error": "invalid_credentials", "message": "Invalid username or password"}, 401)

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(hours=1)
    token_payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": int(expires_at.timestamp()),
        "iat": int(now.timestamp()),
    }
    token = jwt.encode(token_payload, os.environ["JWT_SECRET"], algorithm="HS256")
    return {"token": token}, None


def get_current_user_profile(user_id: int):
    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return None, ({"error": "not_found", "message": "User not found"}, 404)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
    }, None
