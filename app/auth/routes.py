from flask import g, jsonify, request

from app.auth import auth_bp
from app.auth.decorators import require_auth
from app.auth import service as auth_service


@auth_bp.post("/register")
def register():
    result, err = auth_service.register_user(request.get_json(silent=True))
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(result), 201


@auth_bp.post("/login")
def login():
    result, err = auth_service.login_user(request.get_json(silent=True))
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(result), 200


@auth_bp.get("/me")
@require_auth
def me():
    result, err = auth_service.get_current_user_profile(g.current_user_id)
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(result), 200
