import sqlite3

from app.models import Recipe
from app.recipes import data as recipes_data


def _recipe_to_dict(recipe: Recipe) -> dict:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "owner_id": recipe.owner_id,
    }


def list_recipes():
    recipes = Recipe.query.order_by(Recipe.id).all()
    return [_recipe_to_dict(r) for r in recipes]


def get_recipe(recipe_id: int):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return None, ({"error": "recipe not found"}, 404)
    return _recipe_to_dict(recipe), None


def create_recipe(data: dict | None, user_id: int):
    if not data or not data.get("title") or not data.get("ingredients"):
        return None, ({"error": "title and ingredients are required"}, 400)
    try:
        recipe = recipes_data.insert_recipe(
            title=data["title"],
            ingredients=data["ingredients"],
            instructions=data.get("instructions", ""),
            is_public=bool(data.get("is_public", True)),
            owner_id=user_id,
        )
        return recipe, None
    except sqlite3.IntegrityError:
        return None, ({"error": "a recipe with that title already exists"}, 409)


def update_recipe(recipe_id: int, data: dict | None, user_id: int, user_role: str):
    existing = recipes_data.get_recipe_by_id(recipe_id)
    if existing is None:
        return None, ({"error": "recipe not found"}, 404)

    if existing["owner_id"] != user_id and user_role != "admin":
        return None, ({"error": "forbidden", "message": "You cannot modify this recipe"}, 403)

    if not data:
        return None, ({"error": "a JSON body is required"}, 400)

    has_valid_field = any(
        k in data for k in ("title", "ingredients", "instructions", "is_public")
    )
    if not has_valid_field:
        return None, ({"error": "nothing to update"}, 400)

    try:
        recipe = recipes_data.update_recipe_by_id(recipe_id, data)
        return recipe, None
    except sqlite3.IntegrityError:
        return None, ({"error": "a recipe with that title already exists"}, 409)


def delete_recipe(recipe_id: int, user_id: int, user_role: str):
    existing = recipes_data.get_recipe_by_id(recipe_id)
    if existing is None:
        return ({"error": "recipe not found"}, 404)

    if existing["owner_id"] != user_id and user_role != "admin":
        return ({"error": "forbidden", "message": "You cannot modify this recipe"}, 403)

    recipes_data.delete_recipe_by_id(recipe_id)
    return None
