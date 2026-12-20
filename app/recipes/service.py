from sqlalchemy.exc import IntegrityError

from app.extensions import cache, db
from app.models import Rating, Recipe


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

    if recipe.owner_id != user_id and user_role != "admin":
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

    if recipe.owner_id != user_id and user_role != "admin":
        return ({"error": "forbidden", "message": "You cannot modify this recipe"}, 403)

    db.session.delete(recipe)
    db.session.commit()
    return None


def _rating_to_dict(rating: Rating) -> dict:
    return {
        "id": rating.id,
        "score": rating.score,
        "comment": rating.comment,
        "user_id": rating.user_id,
        "username": rating.user.username,
        "recipe_id": rating.recipe_id,
    }


def list_recipe_ratings(recipe_id: int):
    cache_key = f"recipe:{recipe_id}:ratings"
    cached = cache.get(cache_key)
    if cached is not None:
        return cached, None

    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return None, ({"error": "recipe not found"}, 404)

    ratings = [_rating_to_dict(r) for r in recipe.ratings]
    cache.set(cache_key, ratings, timeout=60)
    return ratings, None


def create_recipe_rating(recipe_id: int, data: dict | None, user_id: int):
    recipe = Recipe.query.filter_by(id=recipe_id).first()
    if recipe is None:
        return None, ({"error": "recipe not found"}, 404)

    score = (data or {}).get("score")
    if not isinstance(score, int) or score < 1 or score > 5:
        return None, ({"error": "invalid_request", "message": "score must be an integer between 1 and 5"}, 400)

    comment = (data or {}).get("comment", "")
    rating = Rating(
        score=score,
        comment=comment if isinstance(comment, str) else "",
        user_id=user_id,
        recipe_id=recipe_id,
    )
    db.session.add(rating)
    db.session.commit()
    cache.delete(f"recipe:{recipe_id}:ratings")
    return _rating_to_dict(rating), None
