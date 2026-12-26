# SmartLogi
Smart Delivery Management System (SDMS) for SmartLogi: a logistics and parcel tracking platform modernizing delivery operations across Morocco with zone-based courier assignment, full status history, and support chat.

## Authentication & roles

JWT bearer auth (one short-lived access token with `sub` = user id, `role`, `exp`).
Passwords are hashed with Argon2.

| Endpoint | Access |
|---|---|
| `POST /api/v1/auth/register` | public: creates a client expéditeur account |
| `POST /api/v1/auth/login` | public: OAuth2 form, `username` = email |
| `GET /api/v1/auth/me` | authenticated |
| `POST /api/v1/auth/livreurs` | GESTIONNAIRE: creates the account of a livreur |
| `GET /api/v1/public/colis/{id}/statut` | public: status, last update, destination city |
| `POST /api/v1/chatbot/ask` | public |
| `GET /health` | public |

Roles:

- **GESTIONNAIRE**: full access (CRUD, assignment, history, search, filters, livreur accounts).
- **LIVREUR**: only his assigned colis; can update their status.
- **CLIENT_EXPEDITEUR**: creates colis requests (and their destinataire) and reads his own colis.

Role checks are done in the routers (`require_roles(...)`), ownership checks in `ColisService`.
No token / bad token: `401`. Wrong role or not your colis: `403`.

A colis status can only move forward: `créé → collecté → en stock → en transit → livré`.

Settings (see `.env.example`): `SECRET_KEY` (`openssl rand -hex 32`), `ALGORITHM` (HS256),
`ACCESS_TOKEN_EXPIRE_MINUTES`. The first gestionnaire is created from `GESTIONNAIRE_EMAIL` /
`GESTIONNAIRE_PASSWORD` by `uv run python -m smartlogi.seed` (run automatically in Docker).

## Run with Docker

```bash
cp .env.example .env   # then edit the values
docker compose up --build
```

The app container runs the migrations, the seed, then the API on http://localhost:8000/docs.

## Tests

```bash
# a test PostgreSQL: local one (TEST_DATABASE_URL) or the compose one
docker compose --profile test up -d db_test
export TEST_DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5434/sdms_test

uv run pytest --cov --cov-report=term-missing --cov-report=html
```

- `tests/unit`: services with mocked repositories, JWT, password hashing, mappers.
- `tests/integration`: the API on a real PostgreSQL database.

Coverage reports are in `reports/coverage/` (`coverage.txt` and `html/index.html`).

## Architecture

The application follows a hexagonal architecture with domain services, ports, and module-specific adapters.
