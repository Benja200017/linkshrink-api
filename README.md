# LinkShrink API

*API REST de acortador de URLs (FastAPI + SQLAlchemy) con autenticación JWT y rate limiting.*

A small, well-tested URL shortener REST API built with **FastAPI**, **SQLAlchemy** and **JWT authentication**. Built as a backend-architecture portfolio piece: clean separation of routers/models/schemas, request validation, scoped ownership of resources, rate limiting, and a full automated test suite.

## Features

- **JWT auth** — register/login, links are scoped to the authenticated user.
- **Short links** — create a short code for any URL, or supply a custom alias.
- **Redirects** — `GET /{code}` issues a `302` redirect to the original URL and tracks click counts.
- **Stats** — inspect click count and creation date per link.
- **Rate limiting** — link creation is throttled per IP (`slowapi`) to discourage abuse.
- **Auto-generated docs** — interactive OpenAPI/Swagger UI out of the box.
- **Tests** — `pytest` suite covering auth, ownership, redirects, stats and edge cases, run in CI on every push.

## Tech stack

Python 3.12 · FastAPI · SQLAlchemy 2.0 · SQLite · Pydantic v2 · python-jose (JWT) · passlib (bcrypt) · slowapi · pytest

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

cp .env.example .env             # adjust SECRET_KEY before deploying anywhere real

uvicorn app.main:app --reload
```

The API is now running at `http://localhost:8000`. Interactive docs are at **`http://localhost:8000/docs`** (Swagger UI) and `http://localhost:8000/redoc`.

### Run the tests

```bash
pytest -v
```

## Example usage

```bash
# Register
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "alice", "password": "supersecret1"}'

# Log in (OAuth2 password flow -> form data)
curl -X POST http://localhost:8000/auth/login \
  -d "username=alice&password=supersecret1"
# => {"access_token": "...", "token_type": "bearer"}

# Create a short link
curl -X POST http://localhost:8000/links \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"target_url": "https://example.com/some/very/long/path"}'
# => {"code": "aZ3kQ9x", "short_url": "http://localhost:8000/aZ3kQ9x", ...}

# Follow the short link
curl -i http://localhost:8000/aZ3kQ9x   # -> 302 redirect to the target URL

# Check stats
curl http://localhost:8000/links/aZ3kQ9x/stats -H "Authorization: Bearer <token>"

# List your links / delete one
curl http://localhost:8000/links -H "Authorization: Bearer <token>"
curl -X DELETE http://localhost:8000/links/aZ3kQ9x -H "Authorization: Bearer <token>"
```

## Project structure

```
app/
  main.py           # FastAPI app, middleware, router registration
  config.py         # Settings (env-driven via pydantic-settings)
  database.py       # SQLAlchemy engine/session setup
  models.py         # ORM models: User, Link
  schemas.py        # Pydantic request/response models
  auth.py           # Password hashing + JWT issuing/verification
  crud.py           # Database access layer
  limiter.py        # Shared slowapi Limiter instance
  routers/
    auth_router.py  # /auth/register, /auth/login
    links_router.py # /links, /links/{code}/stats, /{code} redirect
tests/              # pytest suite (in-memory SQLite per test)
```

## Notes

- Storage is SQLite by default for zero-setup local development; swapping `DATABASE_URL` for a Postgres URL works out of the box since access goes entirely through SQLAlchemy.
- This project intentionally favors readability over exhaustive production hardening (e.g. no email verification, no refresh tokens) to keep it a focused, reviewable portfolio sample.

## License

MIT — see [LICENSE](LICENSE).
