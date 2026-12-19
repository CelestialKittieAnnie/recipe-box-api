from flask import Blueprint, g, jsonify, request

from app.middleware import require_auth
from app.services import recipe_service

recipes_bp = Blueprint("recipes", __name__)


@recipes_bp.get("/recipes")
def list_recipes():
    return jsonify(recipe_service.list_recipes())


@recipes_bp.get("/recipes/<int:recipe_id>")
def get_recipe(recipe_id):
    recipe, err = recipe_service.get_recipe(recipe_id)
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(recipe)


@recipes_bp.post("/recipes")
@require_auth
def create_recipe():
    data = request.get_json(silent=True)
    recipe, err = recipe_service.create_recipe(data, g.current_user_id)
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(recipe), 201


@recipes_bp.patch("/recipes/<int:recipe_id>")
@require_auth
def update_recipe(recipe_id):
    data = request.get_json(silent=True)
    recipe, err = recipe_service.update_recipe(
        recipe_id, data, g.current_user_id, g.current_user_role
    )
    if err:
        body, status = err
        return jsonify(body), status
    return jsonify(recipe)


@recipes_bp.delete("/recipes/<int:recipe_id>")
@require_auth
def delete_recipe(recipe_id):
    err = recipe_service.delete_recipe(
        recipe_id, g.current_user_id, g.current_user_role
    )
    if err:
        body, status = err
        return jsonify(body), status
    return "", 204
