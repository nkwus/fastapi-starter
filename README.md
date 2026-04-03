# fastapi-starter

A minimal but complete FastAPI service, managed with [uv](https://docs.astral.sh/uv/). Includes JWT authentication, HTTPS enforcement, a SQLAlchemy database layer, environment-based configuration, and health endpoints. Use this as a starting point when building a new Python API.

---

## What You Get

Out of the box this project gives you:

- **HTTPS enforcement** — every HTTP request is rejected with a `403` error; traffic must use HTTPS.
- **JWT authentication** — a `/auth/token` endpoint that accepts a username and password and returns a signed JSON Web Token.
- **Protected route pattern** — a ready-to-use FastAPI dependency (`require_authenticated_user`) that you attach to any route that should require a valid token.
- **SQLite database** — a SQLAlchemy engine and session helper already wired to a configurable database file; ready for you to add your own ORM models.
- **Health endpoints** — `/api_health` and `/server_local_datetime` so you can confirm the service is running.
- **Environment-based configuration** — all secrets and paths are read from environment variables (or a `.env` file), with safe development defaults so you can run the server immediately without any configuration.
- **Automated tests** — pytest suite covering auth, health routes, and HTTPS enforcement.
- **Sample data** — a ready-to-query SQLite copy of the Sakila DVD-rental database in `resources/data/sakila/` for testing queries while building new features.

---

## Requirements

Before you begin, make sure you have:

- **Python 3.12 or newer** — check with `python3 --version`.
- **uv** — the package manager used by this project.

### Install uv

On Linux, run:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

After installation, if running `uv` gives a "command not found" error, your shell does not know where uv was installed. Add it to your PATH by running:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

To make this permanent, add that same line to the end of your `~/.bashrc` or `~/.zshrc` file, then open a new terminal.

---

## Install Dependencies

From the project root directory, run:

```bash
uv sync --dev
```

This reads `pyproject.toml` and `uv.lock` and installs every required package into an isolated virtual environment managed by uv. You do not need to create a virtual environment yourself — uv handles this automatically.

### What Gets Installed

**Runtime dependencies** (needed to run the API):

| Package | Purpose |
|---|---|
| `fastapi` | The web framework that handles routes, request parsing, and response serialisation |
| `uvicorn` | The ASGI server that runs the FastAPI app |
| `pydantic` | Data validation — used to define the shape of request and response bodies |
| `pydantic-settings` | Loads configuration from environment variables and `.env` files |
| `pyjwt` | Creates and verifies JSON Web Tokens |
| `python-multipart` | Parses HTML form data, required for the OAuth2 login form |
| `sqlalchemy` | The ORM and database toolkit used to talk to the SQLite database |

**Development dependencies** (only needed for running tests):

| Package | Purpose |
|---|---|
| `pytest` | The test runner |
| `httpx` | An HTTP client used by FastAPI's test client to make requests in tests |

---

## Configuration

All configurable values are read from environment variables. A template file called `.env.example` is included in the project root. Copy it to create your own local configuration file:

```bash
cp .env.example .env
```

The `.env` file is **never committed to version control** (it is listed in `.gitignore`). The `.env.example` file shows the available variables and their default development values:

```
DB_PATH=app.db

API_AUTH_USERNAME=admin
API_AUTH_PASSWORD=change-me

JWT_SECRET_KEY=dev-only-secret-change-me
JWT_EXPIRES_MINUTES=30
```

| Variable | Default | Description |
|---|---|---|
| `DB_PATH` | `app.db` | Path to the SQLite database file, relative to the project root |
| `API_AUTH_USERNAME` | `admin` | The username accepted by the `/auth/token` login endpoint |
| `API_AUTH_PASSWORD` | `change-me` | The password accepted by the `/auth/token` login endpoint |
| `JWT_SECRET_KEY` | `dev-only-secret-change-me` | The secret used to sign and verify JWT tokens |
| `JWT_EXPIRES_MINUTES` | `30` | How long a JWT token remains valid after it is issued |

The default values work as-is for local development. **Do not use them in production** — see the [Production Setup](#production-setup) section below.

---

## Set Up HTTPS Locally

The app rejects all plain HTTP requests. Before you can run and test the API locally, you need a locally-trusted TLS certificate. The tool `mkcert` makes this straightforward.

### Why is HTTPS Required?

Sending credentials or JWT tokens over plain HTTP means anyone who can observe your network traffic can read them. The app enforces HTTPS at the middleware level so this can never accidentally happen.

### 1. Install mkcert

On Ubuntu or Debian:

```bash
sudo apt update
sudo apt install -y mkcert libnss3-tools
```

`libnss3-tools` is required so that `mkcert` can register the certificate authority with your browser's trust store. If you use a different Linux distribution, install the equivalent packages for that distro.

### 2. Register the Local Certificate Authority

```bash
mkcert -install
```

This creates a private local certificate authority (CA) on your machine and registers it as trusted. Any certificate you create with `mkcert` from this point forward will be trusted by your browser, `curl`, and Python's `httpx` client without errors.

You only need to run this once per machine.

### 3. Create a Certificate for Localhost

From the project root:

```bash
mkdir -p certs
mkcert -key-file certs/localhost-key.pem -cert-file certs/localhost.pem localhost 127.0.0.1 ::1
```

This generates two files:

- `certs/localhost.pem` — the certificate (given to clients to verify your server's identity)
- `certs/localhost-key.pem` — the private key (kept secret on your server)

These files are listed in `.gitignore` and must not be committed to version control.

---

## Run The API

Once your certificates are in place, start the server with:

```bash
uv run uvicorn main:app --reload --host 127.0.0.1 --port 8443 --ssl-certfile certs/localhost.pem --ssl-keyfile certs/localhost-key.pem
```

What each part of this command means:

| Part | Meaning |
|---|---|
| `uv run` | Run the command using the project's managed virtual environment |
| `uvicorn main:app` | Start the Uvicorn server, loading the `app` object from `main.py` |
| `--reload` | Automatically restart the server when you save a Python file (useful during development) |
| `--host 127.0.0.1` | Only accept connections from your own machine |
| `--port 8443` | Listen on port 8443 |
| `--ssl-certfile` / `--ssl-keyfile` | Enable TLS using your local certificate and key |

The server is now running at `https://127.0.0.1:8443`. Leave this terminal open while you test. Stop the server with `Ctrl+C`.

To use a different port, replace `8443` with your chosen port number in both the start command and any URLs below.

---

## Verify the API is Running

Open a second terminal and run:

```bash
curl https://127.0.0.1:8443/api_health
```

Expected response:

```json
{
  "message": "notes-api is available and running",
  "status": "ok",
  "uptime_seconds": 3
}
```

You can also open the interactive Swagger documentation in your browser:

```
https://127.0.0.1:8443/docs
```

Swagger lets you explore and call every endpoint without writing any `curl` commands.

### Confirm HTTPS Enforcement

To confirm that plain HTTP requests are rejected, run:

```bash
curl http://127.0.0.1:8443/api_health
```

Expected response (`403 Forbidden`):

```json
{
  "detail": "HTTPS is required for all requests."
}
```

---

## Endpoints

### `GET /api_health`

Returns basic service status. No authentication required.

```bash
curl https://127.0.0.1:8443/api_health
```

Response:

```json
{
  "message": "notes-api is available and running",
  "status": "ok",
  "uptime_seconds": 42
}
```

`uptime_seconds` is the number of seconds the server process has been running.

---

### `GET /server_local_datetime`

Returns the server's current local date and time as an ISO 8601 string. No authentication required.

```bash
curl https://127.0.0.1:8443/server_local_datetime
```

Response:

```json
{
  "message": "Current server local date and time: 2026-04-01T14:30:00.000000",
  "status": "ok"
}
```

---

### `POST /auth/token`

Accepts a username and password and returns a JWT access token. The request body must be sent as HTML form data (`application/x-www-form-urlencoded`), not JSON.

```bash
curl -X POST https://127.0.0.1:8443/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=change-me"
```

Successful response:

```json
{
  "access_token": "<signed-jwt-string>",
  "token_type": "bearer"
}
```

If the credentials are wrong, you will receive a `401 Unauthorized` response:

```json
{
  "detail": "Invalid username or password."
}
```

---

## Authentication

This section explains how authentication works end-to-end and how to protect your own routes.

### How It Works

1. A client sends its username and password to `POST /auth/token`.
2. The server verifies the credentials against `API_AUTH_USERNAME` and `API_AUTH_PASSWORD`.
3. If they match, the server creates a JWT — a short, signed string that encodes the username and an expiry time — and returns it.
4. The client stores the JWT and includes it in subsequent requests using the `Authorization: Bearer <token>` header.
5. Protected routes call the `require_authenticated_user` dependency, which decodes the JWT, verifies the signature, and checks it has not expired. If anything is wrong the request is rejected with `401 Unauthorized`.

### Getting a Token

```bash
curl -X POST https://127.0.0.1:8443/auth/token \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=change-me"
```

Save the `access_token` value from the response. You will pass it in the `Authorization` header of subsequent requests.

### Calling a Protected Route

Once you have a token, include it in the `Authorization` header:

```bash
curl https://127.0.0.1:8443/your-protected-route \
  -H "Authorization: Bearer <paste-token-here>"
```

### Adding Authentication to Your Own Routes

Import the `require_authenticated_user` dependency and add it to any route function parameter using `Depends`:

```python
from typing import Annotated
from fastapi import Depends
from app.security.auth import require_authenticated_user

@router.get("/my-protected-route")
def my_route(username: Annotated[str, Depends(require_authenticated_user)]) -> dict:
    return {"message": f"Hello, {username}"}
```

When this route receives a request, FastAPI will automatically call `require_authenticated_user` first. If the token is missing, invalid, or expired, FastAPI returns a `401` response before your function runs. If the token is valid, the verified `username` string is passed into your function.

---

## Run the Tests

```bash
uv run pytest -q
```

The `-q` flag gives compact output. For more detail (including which tests ran), omit it:

```bash
uv run pytest
```

The test suite covers:

- The health endpoints return the correct shape and values.
- The auth endpoint returns a bearer token for valid credentials and rejects invalid ones.
- Plain HTTP requests are blocked with a `403`.

### How Tests Are Isolated

The test configuration in `tests/conftest.py` ensures tests are fully isolated from your development environment:

- A **separate database file** (`tests/test.db`) is created before each test and deleted afterwards — your development `app.db` is never touched.
- **Fixed credentials and a test JWT secret** are set via environment variables so tests do not depend on your `.env` file.
- A **`TestClient`** from FastAPI is used instead of a real running server, so no network port is needed.

---

## Production Setup

Before deploying, replace every default value with secure production values.

Set environment variables on your server (or use your platform's secrets manager):

```bash
export API_AUTH_USERNAME="my-service-account"
export API_AUTH_PASSWORD="<long-random-password>"
export JWT_SECRET_KEY="<at-least-32-random-bytes>"
export JWT_EXPIRES_MINUTES="30"
export DB_PATH="/var/data/myapp.db"
```

To generate a cryptographically random secret key, run:

```bash
python3 -c "import secrets; print(secrets.token_hex(32))"
```

Start the server with a real TLS certificate (e.g. from Let's Encrypt):

```bash
uv run uvicorn main:app --host 0.0.0.0 --port 443 --ssl-certfile /path/to/fullchain.pem --ssl-keyfile /path/to/privkey.pem
```

**Never commit** `.env` or certificate private keys to version control.

---

## Sample Data

The `resources/data/sakila/` folder contains a ready-to-use SQLite copy of the [Sakila sample database](https://dev.mysql.com/doc/sakila/en/) — a fictitious DVD rental store with tables for films, actors, customers, rentals, payments, and inventory.

The pre-built database file is `resources/data/sakila/sqlite-sakila-db/sqlite-sakila.sq` and can be opened directly with any SQLite client or the Python `sqlite3` module:

```python
import sqlite3

conn = sqlite3.connect("resources/data/sakila/sqlite-sakila-db/sqlite-sakila.sq")
cursor = conn.cursor()
cursor.execute("SELECT title, release_year FROM film LIMIT 5")
for row in cursor.fetchall():
    print(row)
conn.close()
```

The SQL scripts used to create the schema and insert the data are also included in that folder if you want to recreate the database or inspect the structure.

This dataset is useful when you are building new routes or services and want realistic relational data to query without having to create your own test records.

---

## Project Structure

```text
.
├── app/
│   ├── config.py            # Settings class — reads environment variables and .env
│   ├── database.py          # SQLAlchemy engine, session helper, and Base class
│   ├── startup.py           # FastAPI lifespan hook — creates DB tables on startup
│   ├── middleware/
│   │   └── https.py         # Middleware that rejects non-HTTPS requests with 403
│   ├── models/              # SQLAlchemy ORM models — add your database tables here
│   ├── routes/
│   │   ├── __init__.py      # Collects all routers for main.py to register
│   │   ├── base.py          # BaseRoute class and shared HealthResponse schema
│   │   ├── api_health.py    # GET /api_health
│   │   ├── auth.py          # POST /auth/token
│   │   └── local_datetime.py # GET /server_local_datetime
│   ├── schemas/             # Pydantic request/response models — add yours here
│   │   └── auth.py          # TokenResponse schema
│   ├── security/
│   │   ├── auth.py          # Public re-exports of authenticate, token, and dependency helpers
│   │   ├── authenticate.py  # Credential verification logic
│   │   ├── dependencies.py  # require_authenticated_user FastAPI dependency
│   │   ├── settings.py      # Thin wrappers over config values for the security layer
│   │   └── tokens.py        # JWT creation and decoding
│   └── services/            # Business logic and data access — add yours here
│       ├── local_datetime.py # Returns the current local datetime as an ISO string
│       └── uptime.py        # Calculates server uptime in seconds
├── resources/
│   └── data/
│       └── sakila/          # Sakila sample SQLite database and SQL scripts
├── tests/
│   ├── conftest.py          # Shared fixtures: test DB, TestClient, auth headers
│   ├── routes/
│   │   ├── test_auth_routes.py    # Tests for POST /auth/token
│   │   └── test_health_routes.py  # Tests for health endpoints and HTTPS enforcement
│   └── services/
│       └── test_datetime_service.py # Tests for the datetime service
├── certs/                   # Local TLS certificates (not committed — see .gitignore)
├── .env.example             # Template showing all supported environment variables
├── main.py                  # FastAPI app entry point
└── pyproject.toml           # Project metadata and dependencies
```

### Layer Responsibilities

| Layer | Folder | Responsibility |
|---|---|---|
| Entry point | `main.py` | Creates the `FastAPI` app, registers middleware and routers |
| Routes | `app/routes/` | Defines HTTP endpoints; validates input and output shapes |
| Services | `app/services/` | Contains business logic; no knowledge of HTTP |
| Models | `app/models/` | SQLAlchemy ORM table definitions |
| Schemas | `app/schemas/` | Pydantic models for request/response data structures |
| Security | `app/security/` | JWT creation/decoding, credential verification, auth dependency |
| Database | `app/database.py` | Engine creation, session management, table initialisation |
| Config | `app/config.py` | Reads and caches all environment variables |

When adding a new feature, the typical pattern is:

1. Define a database table in `app/models/`.
2. Add any request or response shapes to `app/schemas/`.
3. Write the data access or business logic in `app/services/`.
4. Create a route in `app/routes/` that calls the service.
5. Register the new router in `app/routes/__init__.py`.

### Useful Local URLs

Once the server is running on port 8443:

| URL | Description |
|---|---|
| `https://127.0.0.1:8443/api_health` | Health check |
| `https://127.0.0.1:8443/server_local_datetime` | Server datetime |
| `https://127.0.0.1:8443/auth/token` | Login (POST) |
| `https://127.0.0.1:8443/docs` | Interactive Swagger UI |
| `https://127.0.0.1:8443/openapi.json` | Raw OpenAPI schema |

