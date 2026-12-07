# Recipe Box API

A Flask + SQLite REST API for managing recipes with **user registration, salted `scrypt` password hashing, JSON Web Token (JWT) authentication, and owner/admin role-based access control** (built for BE104).

## Features

- **Public Recipe Reads** — Anyone can list all recipes (`GET /recipes`) or fetch a single recipe (`GET /recipes/<id>`).
- **Protected Recipe Writes** — Creating (`POST /recipes`), updating (`PATCH /recipes/<id>`), and deleting (`DELETE /recipes/<id>`) require a valid `Authorization: Bearer <token>` header via the `@require_auth` middleware decorator.
- **User Accounts & Password Hashing** (`auth.py`) — `/register` and `/login` store and verify passwords using Werkzeug's salted `scrypt` hashing.
- **Ownership & Admin RBAC** — Only a recipe's owner (or a user with `role == "admin"`) can modify or delete a recipe; unauthorized writes return `403 Forbidden`.
- **Security Audit Log** — Verification test results are documented in [`SECURITY_NOTES.md`](./SECURITY_NOTES.md).

## Setup & Run

Requires Python 3.10+ (`flask`, `pyjwt`, `python-dotenv`).

1. Set `JWT_SECRET` in a `.env` file (gitignored):
   ```env
   JWT_SECRET=your-secret-key
   ```
2. Initialize the SQLite database (`recipes.db`) and start the Flask server:
   ```bash
   python init_db.py
   python app.py
   ```

## Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| `GET` | `/` | Public | Health/welcome JSON |
| `POST` | `/register` | Public | Register a new user (`username`, `email`, `password`) |
| `POST` | `/login` | Public | Authenticate and receive an HS256 JWT (`1h` expiry) |
| `GET` | `/recipes` | Public | List all recipes |
| `GET` | `/recipes/<id>` | Public | Get a recipe by ID |
| `POST` | `/recipes` | Bearer JWT | Create a new recipe owned by the caller |
| `PATCH` | `/recipes/<id>` | Bearer JWT (Owner/Admin) | Update recipe fields |
| `DELETE` | `/recipes/<id>` | Bearer JWT (Owner/Admin) | Delete a recipe |
