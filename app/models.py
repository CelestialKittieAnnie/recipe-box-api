from app.db import get_db


def recipe_to_dict(row):
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": row["ingredients"],
        "instructions": row["instructions"],
        "is_public": bool(row["is_public"]),
        "owner_id": row["owner_id"],
    }


def get_all_recipes():
    rows = get_db().execute("SELECT * FROM recipes ORDER BY id").fetchall()
    return [recipe_to_dict(r) for r in rows]


def get_recipe_by_id(recipe_id: int):
    row = get_db().execute(
        "SELECT * FROM recipes WHERE id = ?", (recipe_id,)
    ).fetchone()
    return recipe_to_dict(row) if row is not None else None


def insert_recipe(title: str, ingredients: str, instructions: str, is_public: bool, owner_id: int):
    db = get_db()
    cur = db.execute(
        "INSERT INTO recipes (title, ingredients, instructions, is_public, owner_id)"
        " VALUES (?, ?, ?, ?, ?)",
        (title, ingredients, instructions, 1 if is_public else 0, owner_id),
    )
    db.commit()
    return get_recipe_by_id(cur.lastrowid)


def update_recipe_by_id(recipe_id: int, updates: dict):
    db = get_db()
    fields, values = [], []
    for column in ("title", "ingredients", "instructions"):
        if column in updates:
            fields.append(f"{column} = ?")
            values.append(updates[column])
    if "is_public" in updates:
        fields.append("is_public = ?")
        values.append(1 if updates["is_public"] else 0)

    values.append(recipe_id)
    db.execute(f"UPDATE recipes SET {', '.join(fields)} WHERE id = ?", values)
    db.commit()
    return get_recipe_by_id(recipe_id)


def delete_recipe_by_id(recipe_id: int):
    db = get_db()
    db.execute("DELETE FROM recipes WHERE id = ?", (recipe_id,))
    db.commit()
