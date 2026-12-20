from datetime import datetime, timedelta, timezone
import os

from flask import Blueprint, jsonify, request
import jwt
from sqlalchemy.exc import IntegrityError

from auth import hash_password, verify_password
from users_service.extensions import db
from users_service.models import User

users_bp = Blueprint("users", __name__)


@users_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")

    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "invalid_request", "message": "username is required"}), 400
    if not isinstance(email, str) or not email.strip():
        return jsonify({"error": "invalid_request", "message": "email is required"}), 400
    if not isinstance(password, str) or not password:
        return jsonify({"error": "invalid_request", "message": "password is required"}), 400

    user = User(
        username=username.strip(),
        email=email.strip().lower(),
        password_hash=hash_password(password),
    )
    db.session.add(user)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "conflict", "message": "username or email already exists"}), 409

    return jsonify({"id": user.id, "username": user.username, "email": user.email}), 201


@users_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if not isinstance(username, str) or not isinstance(password, str):
        return jsonify({"error": "invalid_request"}), 400

    user = User.query.filter_by(username=username).first()
    if user is None or not verify_password(user.password_hash, password):
        return jsonify({"error": "invalid_credentials", "message": "Invalid username or password"}), 401

    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": int((now + timedelta(hours=1)).timestamp()),
        "iat": int(now.timestamp()),
    }
    token = jwt.encode(payload, os.environ["JWT_SECRET"], algorithm="HS256")
    return jsonify({"token": token}), 200


@users_bp.get("/me")
def me():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer ") or len(auth_header.split(" ", 1)) < 2:
        return jsonify({"error": "unauthorized"}), 401
    token = auth_header.split(" ", 1)[1]
    try:
        payload = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=["HS256"])
        user_id = int(payload["sub"])
    except jwt.InvalidTokenError:
        return jsonify({"error": "unauthorized"}), 401

    user = User.query.filter_by(id=user_id).first()
    if user is None:
        return jsonify({"error": "not_found"}), 404
    return jsonify({"id": user.id, "username": user.username, "email": user.email, "role": user.role}), 200
