import asyncio

from flask import current_app, g, jsonify, request
import httpx

from app.auth.decorators import require_auth
from app.extensions import cache
from app.models import Recipe
from app.recipes import recipes_bp
from app.recipes import service as recipes_service


@recipes_bp.get("/recipes")
@require_auth
@cache.cached(timeout=60, key_prefix="recipes_list")
def list_recipes():
    return jsonify(recipes_service.list_recipes())


@recipes_bp.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe, err = recipes_service.get_recipe(recipe_id)
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(recipe)


@recipes_bp.post("/recipes")
@require_auth
def create_recipe():
    data = request.get_json(silent=True)
    recipe, err = recipes_service.create_recipe(data, g.current_user_id)
    if err:
        body, status = err
        return jsonify(body), status
    cache.delete("recipes_list")
    return jsonify(recipe), 201


@recipes_bp.patch("/recipes/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    recipe, err = recipes_service.update_recipe(
        recipe_id, data, g.current_user_id, g.current_user_role
    )
    if err:
        body, status = err
        return jsonify(body), status
    cache.delete("recipes_list")
    return jsonify(recipe)


@recipes_bp.delete("/recipes/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    err = recipes_service.delete_recipe(
        recipe_id, g.current_user_id, g.current_user_role
    )
    if err:
        body, status = err
        return jsonify(body), status
    cache.delete("recipes_list")
    return "", 204


@recipes_bp.get("/recipes/<int:recipe_id>/ratings")
def list_recipe_ratings(recipe_id):
    ratings, err = recipes_service.list_recipe_ratings(recipe_id)
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(ratings), 200


@recipes_bp.post("/recipes/<int:recipe_id>/ratings")
@require_auth
def create_recipe_rating(recipe_id):
    data = request.get_json(silent=True)
    rating, err = recipes_service.create_recipe_rating(
        recipe_id, data, g.current_user_id
    )
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(rating), 201


@recipes_bp.get("/recipes/async-slow")
async def async_slow():
    first_recipe = Recipe.query.first()
    base_url = current_app.config["SLOW_SERVICE_URL"]
    ingredients = ["rice", "milk", "apple"]
    async with httpx.AsyncClient() as client:
        tasks = [client.get(f"{base_url}/nutrition/{item}") for item in ingredients]
        responses = await asyncio.gather(*tasks)
    return jsonify({
        "first_recipe": first_recipe.title if first_recipe else None,
        "nutrition": [r.json() for r in responses],
    }), 200


@recipes_bp.get("/recipes/async-nutrition")
async def async_nutrition():
    base_url = current_app.config["SLOW_SERVICE_URL"]
    ingredients = ["rice", "milk", "apple"]
    timeout_seconds = 1.5
    try:
        async with httpx.AsyncClient() as client:
            tasks = [client.get(f"{base_url}/nutrition/{item}") for item in ingredients]
            responses = await asyncio.wait_for(
                asyncio.gather(*tasks), timeout=timeout_seconds
            )
        return jsonify({
            "nutrition": [r.json() for r in responses],
            "fallback": False,
        }), 200
    except asyncio.TimeoutError:
        return jsonify({
            "nutrition": [],
            "fallback": True,
            "reason": "slow service timeout",
        }), 200
    except httpx.HTTPError:
        return jsonify({
            "nutrition": [],
            "fallback": True,
            "reason": "slow service unavailable",
        }), 200
