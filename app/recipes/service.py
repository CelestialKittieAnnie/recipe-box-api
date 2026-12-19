from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models import Recipe


def _recipe_to_dict(recipe: Recipe) -> dict:
    return {
        "id": recipe.id,
        "title": recipe.title,
        "ingredients": recipe.ingredients,
        "instructions": recipe.instructions,
        "is_public": bool(recipe.is_public),
        "prep_time": recipe.prep_time,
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

    recipe = Recipe(
        title=data["title"],
        ingredients=data["ingredients"],
        instructions=data.get("instructions", ""),
        is_public=1 if data.get("is_public", True) else 0,
        owner_id=user_id,
    )
    db.session.add(recipe)
    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, ({"error": "a recipe with that title already exists"}, 409)

    return _recipe_to_dict(recipe), None


def update_recipe(recipe_id: int, data: dict | None, user_id: int, user_role: str):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return None, ({"error": "recipe not found"}, 404)

    if recipe.user.id != user_id and user_role != "admin":
        return None, ({"error": "forbidden", "message": "You cannot modify this recipe"}, 403)

    if not data:
        return None, ({"error": "a JSON body is required"}, 400)

    updated = False
    for field in ("title", "ingredients", "instructions"):
        if field in data:
            setattr(recipe, field, data[field])
            updated = True
    if "is_public" in data:
        recipe.is_public = 1 if data["is_public"] else 0
        updated = True

    if not updated:
        return None, ({"error": "nothing to update"}, 400)

    try:
        db.session.commit()
    except IntegrityError:
        db.session.rollback()
        return None, ({"error": "a recipe with that title already exists"}, 409)

    return _recipe_to_dict(recipe), None


def delete_recipe(recipe_id: int, user_id: int, user_role: str):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return ({"error": "recipe not found"}, 404)

    if recipe.user.id != user_id and user_role != "admin":
        return ({"error": "forbidden", "message": "You cannot modify this recipe"}, 403)

    db.session.delete(recipe)
    db.session.commit()
    return None
