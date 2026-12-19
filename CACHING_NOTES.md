# Caching Notes

## Endpoints that must never be cached

- `POST /login` — returns a user-specific JWT token and must always validate credentials fresh; caching could leak tokens between users.
- `POST /register` — creates a new user account in the database; caching would skip persistence and break uniqueness/validation.
- `GET /me` — returns the authenticated user's own profile (`id`, `username`, `email`, `role`); caching without per-user keys would leak one user's profile to another.
- `POST /recipes`, `PATCH /recipes/<id>`, `DELETE /recipes/<id>` — mutate database state and enforce per-user ownership/admin checks; write endpoints must never be cached.
