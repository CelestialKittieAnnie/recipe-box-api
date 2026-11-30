# Security notes

## 2026-11-28

- Anonymous `GET /recipes` → `200 OK`, returns full recipe list (titles, ingredients, instructions).
- Anonymous `PATCH /recipes/1` → `200 OK`, successfully updates recipe fields.
- Anonymous `DELETE /recipes/1` → `204 NO CONTENT`, recipe removed; follow-up `GET /recipes/1` → `404 NOT FOUND`.

## 2026-11-29 Security Audit

### 1. Safe Password Storage
- **Tested:** Inspected `users` table password column in SQLite (`recipes.db`).
- **Expected:** Passwords stored as modern cryptographic salt + hash strings; no plaintext or partial credentials.
- **Actual:** All credentials stored as 162-character `scrypt:32768:8:1` hashes via Werkzeug (`scrypt`). Zero plaintext secrets.
- **Result:** PASS

### 2. Identity Verification
- **Tested:** Anonymous vs authenticated access on write route `POST /recipes`.
- **Expected:** Anonymous requests rejected with `401 Unauthorized`; valid Bearer JWT accepted with `201 Created`.
- **Actual:**
  - Anonymous `POST /recipes` → `401 Unauthorized` (`"Missing or invalid Authorization header"`)
  - Authenticated `POST /recipes` → `201 Created`
- **Result:** PASS

### 3. Access Control & Authorization (BOLA / RBAC)
- **Tested:** Ownership checks and role hierarchy on `PATCH /recipes/8` (owned by user 3).
- **Expected:** Owner write permitted (`200`), cross-user write blocked (`403`), admin override permitted (`200`).
- **Actual:**
  - Owner (`anna_test1`): `PATCH /recipes/8` → `200 OK`
  - Other User (`mage2`): `PATCH /recipes/8` → `403 Forbidden` (`"You cannot modify this recipe"`)
  - Admin (`mage1`): `PATCH /recipes/8` → `200 OK`
- **Result:** PASS

### 4. Centralized Middleware Coverage & Exploit Regression
- **Tested:** Code audit of route decorators and runtime regression test against historical unauthenticated exploit.
- **Expected:** Centralized `@require_auth` protects all write routes (`POST /recipes`, `PATCH /recipes/<id>`, `DELETE /recipes/<id>`); historical exploit fails.
- **Actual:**
  - Anonymous `PATCH /recipes/1` → `401 Unauthorized` (previously `200 OK`).
  - Read routes (`GET /recipes`, `GET /recipes/<id>`) remain public by design.
- **Result:** PASS

