# Security notes

## 2026-11-28

- Anonymous `GET /recipes` → `200 OK`, returns full recipe list (titles, ingredients, instructions).
- Anonymous `PATCH /recipes/1` → `200 OK`, successfully updates recipe fields.
- Anonymous `DELETE /recipes/1` → `204 NO CONTENT`, recipe removed; follow-up `GET /recipes/1` → `404 NOT FOUND`.
