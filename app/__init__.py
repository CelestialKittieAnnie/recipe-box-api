from functools import wraps
import jwt
from datetime import datetime, timedelta, timezone

import sqlite3

from flask import Flask, current_app, g, jsonify, request

from auth import hash_password, verify_password

from dotenv import load_dotenv
import os

load_dotenv()

from .config import CONFIG_MAP

JWT_SECRET = os.environ["JWT_SECRET"]


def create_app(config_name: str = "development"):
    if config_name not in CONFIG_MAP:
        raise ValueError(f"Unknown config_name: {config_name}")

    app = Flask(__name__)
    app.config.from_object(CONFIG_MAP[config_name])

    @app.teardown_appcontext
    def close_db(exception):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.get("/")
    def hello():
        return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})

    from app.routes.auth import auth_bp
    from app.routes.recipes import recipes_bp

    app.register_blueprint(auth_bp, url_prefix="")
    app.register_blueprint(recipes_bp, url_prefix="")

    return app


# app = Flask(__name__)  # will be removed after the refactor


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "unauthorized", "message": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
            g.current_user_id = int(payload["sub"])
            g.current_user_role = payload.get("role", "user")
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "unauthorized", "message": "Token has expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "unauthorized", "message": "Invalid token"}), 401

        return f(*args, **kwargs)
    return decorated



