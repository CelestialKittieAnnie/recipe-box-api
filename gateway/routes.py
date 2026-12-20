import asyncio

from flask import Blueprint, current_app, jsonify, request
import httpx

gateway_bp = Blueprint("gateway", __name__)


@gateway_bp.post("/login")
async def login():
    users_url = current_app.config["USERS_SERVICE_URL"]
    timeout = current_app.config["REQUEST_TIMEOUT"]
    async with httpx.AsyncClient() as client:
        resp = await asyncio.wait_for(
            client.post(f"{users_url}/login", json=request.get_json(silent=True) or {}),
            timeout=timeout,
        )
    return jsonify(resp.json()), resp.status_code


async def _fetch_service(client: httpx.AsyncClient, url: str, headers: dict, timeout: float) -> dict:
    try:
        resp = await asyncio.wait_for(client.get(url, headers=headers), timeout=timeout)
        if resp.status_code >= 400:
            return {"status": "error", "reason": f"http_{resp.status_code}", "data": resp.json()}
        return {"status": "ok", "data": resp.json()}
    except asyncio.TimeoutError:
        return {"status": "error", "reason": "timeout"}
    except httpx.HTTPError:
        return {"status": "error", "reason": "connection_error"}


@gateway_bp.get("/me")
async def me():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return jsonify({"error": "unauthorized", "message": "Missing Authorization header"}), 401

    users_url = current_app.config["USERS_SERVICE_URL"]
    recipes_url = current_app.config["RECIPES_SERVICE_URL"]
    internal_token = current_app.config["INTERNAL_SERVICE_TOKEN"]
    timeout = current_app.config["REQUEST_TIMEOUT"]

    user_headers = {"Authorization": auth_header}
    recipe_headers = {
        "Authorization": auth_header,
        "X-Internal-Service-Token": internal_token,
    }

    async with httpx.AsyncClient() as client:
        user_res, recipes_res = await asyncio.gather(
            _fetch_service(client, f"{users_url}/me", user_headers, timeout),
            _fetch_service(client, f"{recipes_url}/recipes", recipe_headers, timeout),
        )

    return jsonify({"user": user_res, "recipes": recipes_res}), 200
