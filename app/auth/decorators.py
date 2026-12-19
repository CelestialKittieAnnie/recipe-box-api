from functools import wraps
import os

from flask import g, jsonify, request
import jwt


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "unauthorized", "message": "Missing or invalid Authorization header"}), 401

        token = auth_header.split(" ")[1]
        try:
            payload = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=["HS256"])
            g.current_user_id = int(payload["sub"])
            g.current_user_role = payload["role"]
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "unauthorized", "message": "Token has expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "unauthorized", "message": "Invalid token"}), 401

        return f(*args, **kwargs)
    return decorated
