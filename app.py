from functools import wraps
import jwt
from datetime import datetime, timedelta, timezone
"""Recipe Box API — BE104 course skeleton.

A working Flask + SQLite CRUD API for recipes. It stores data perfectly —
and it trusts everyone. There is no authentication and no authorization yet.
That is the point: you will add both, lesson by lesson, in Units 2 and 3.
"""

import sqlite3

from flask import Flask, g, jsonify, request

from auth import hash_password, verify_password

from dotenv import load_dotenv
import os

load_dotenv()

JWT_SECRET = os.environ["JWT_SECRET"]

DATABASE = "recipes.db"

app = Flask(__name__)


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }


@app.get("/")
def hello():
    return jsonify({"message": "Recipe Box API", "recipes": "/recipes"})


@app.get("/recipes")
def list_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return jsonify([recipe_to_dict(r) for r in rows])


@app.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    if row is None:
        return jsonify({"error": "recipe not found"}), 404
    return jsonify(recipe_to_dict(row))


@app.post("/recipes")
def create_recipe():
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
    data = request.get_json(silent=True)
    if not data or not data.get("title") or not data.get("ingredients"):
        return jsonify({"error": "title and ingredients are required"}), 400
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
            " VALUES (?, ?, ?, ?, ?)",
            (
                data["title"],
                data["ingredients"],
                data.get("instructions", ""),
                1 if data.get("is_public", True) else 0,
                g.current_user_id,
            ),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409
    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return jsonify(recipe_to_dict(row)), 201


@app.patch("/recipes/<int:recipe_id>")
def update_recipe(recipe_id):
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

    db = get_db()
    existing = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if existing is None:
        return jsonify({"error": "recipe not found"}), 404

    if existing["owner_id"] != g.current_user_id and g.current_user_role != "admin":
        return jsonify({"error": "forbidden", "message": "You cannot modify this recipe"}), 403

    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "a JSON body is required"}), 400

    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in data:
            fields.append(f"{column} = ?")
            values.append(data[column])
    if "is_public" in data:
        fields.append("is_public = ?")
        values.append(1 if data["is_public"] else 0)
    if not fields:
        return jsonify({"error": "nothing to update"}), 400

    values.append(recipe_id)
    try:
        cur = db.execute(
            f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "a recipe with that title already exists"}), 409

    row = db.execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return jsonify(recipe_to_dict(row))

@app.delete("/recipes/<int:recipe_id>")
def delete_recipe(recipe_id):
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

    db = get_db()
    existing = db.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if existing is None:
        return jsonify({"error": "recipe not found"}), 404

    # Authorization check: owner OR admin
    if existing["owner_id"] != g.current_user_id and g.current_user_role != "admin":
        return jsonify({"error": "forbidden", "message": "You cannot modify this recipe"}), 403

    cur = db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
    if cur.rowcount == 0:
        return jsonify({"error": "recipe not found"}), 404
    return "", 204

@app.post("/register")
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


@app.post("/login")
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


if __name__ == "__main__":
    app.run(debug=True)
