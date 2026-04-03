# Code Review — fastapi-starter

Senior dev review conducted 2026-04-01. Issues are grouped by severity and ordered within each group from most to least impactful. Check items off as they are resolved.

---

## Critical / Security

- [ ] **#1 — Timing-attack-vulnerable credential comparison** (`app/security/authenticate.py`)
  - `==` short-circuits: if the username doesn't match, the password comparison is skipped, leaking whether the username was correct.
  - Replace with `hmac.compare_digest()` on both username and password, evaluated independently.

- [ ] **#2 — No rate limiting on the login endpoint** (`app/routes/auth.py`)
  - `POST /auth/token` accepts unlimited requests; trivially brute-forceable.
  - Add `slowapi` (the standard FastAPI rate-limiting library) and apply a limit to the auth route.

- [ ] **#3 — HTTPS middleware breaks behind a reverse proxy** (`app/middleware/https.py`)
  - In any realistic deployment (nginx, AWS ALB, Kubernetes ingress, Cloud Run), TLS is terminated upstream and traffic arrives at the app as plain HTTP. The scheme check `request.url.scheme != "https"` will block **all** traffic with `403`.
  - Also check the `X-Forwarded-Proto: https` header from trusted proxies, or use Uvicorn's `--proxy-headers` flag with `--forwarded-allow-ips`.

---

## High / Correctness

- [ ] **#4 — Secrets stored as `str` instead of `SecretStr`** (`app/config.py`)
  - `api_auth_password` and `jwt_secret_key` are plain strings. They will appear in `repr()`, `model_dump()`, logging output, and error tracker payloads (e.g. Sentry) in plain text.
  - Change both fields to Pydantic's `SecretStr` type and call `.get_secret_value()` at the use site.

- [ ] **#5 — `declarative_base()` is deprecated in SQLAlchemy 2.0** (`app/database.py`)
  - The project targets `sqlalchemy>=2.0.0` but uses the 1.x API. A deprecation warning fires at runtime.
  - Replace with the modern class-based form:
    ```python
    from sqlalchemy.orm import DeclarativeBase
    class Base(DeclarativeBase): pass
    ```

- [ ] **#6 — `future=True` is a no-op in SQLAlchemy 2.x** (`app/database.py`)
  - `future=True` was the 1.4 opt-in flag for 2.0 behaviour. It is ignored (and may warn) in 2.x.
  - Remove the argument.

- [ ] **#7 — Session not rolled back on exception** (`app/database.py`)
  - If an exception is raised inside a `with session() as db:` block, the session is closed but not rolled back, leaving the engine connection in a potentially dirty state.
  - Add `except: db_session.rollback(); raise` before the `finally` block.

- [ ] **#8 — Naive datetime returned from API** (`app/services/local_datetime.py`)
  - `datetime.now().isoformat()` produces a timezone-naive string (e.g. `2026-04-01T14:30:00`). API consumers cannot determine whether this is UTC, UTC+1, or anything else.
  - Use `datetime.now().astimezone().isoformat()` to include the UTC offset in the output.

- [ ] **#9 — API version hardcoded and will drift** (`main.py`)
  - `FastAPI(version="0.1.0")` is duplicated from `pyproject.toml`. These will diverge.
  - Read the version dynamically:
    ```python
    from importlib.metadata import version
    FastAPI(version=version("fastapi-starter"), ...)
    ```

---

## Medium / Design

- [ ] **#10 — Class-based route pattern is non-idiomatic** (`app/routes/*.py`)
  - Every route module wraps an `APIRouter` in a class (`ApiHealthRoute`, `AuthRoute`, etc.) but holds no instance state — the classes exist only to call `add_api_route` in `__init__`. This adds indirection and surprises anyone familiar with FastAPI.
  - Use standard `APIRouter` with decorator syntax. If shared dependencies are needed, use `APIRouter(dependencies=[...])`.

- [ ] **#11 — Redundant indirection layer in security settings** (`app/security/settings.py`)
  - Four thin wrapper functions (`jwt_secret()`, `jwt_expires_minutes()`, `auth_username()`, `auth_password()`) each do nothing except call `get_settings()` and return a field. They add a layer to maintain for no benefit.
  - Remove the module; call `get_settings()` directly at each use site.

- [ ] **#12 — Unnecessary factory function pattern in startup** (`app/startup.py`)
  - `build_lifespan()` is a factory that returns a locally-defined function without receiving any configuration parameters. A factory with no parameters is just a function call with extra steps.
  - Define the lifespan coroutine at module level and reference it directly in `main.py`.

- [ ] **#13 — Response schemas defined in routing infrastructure** (`app/routes/base.py`)
  - `HealthResponse` and `ApiHealthResponse` are Pydantic response models — data shapes — but they live in `base.py` alongside `APIRouter` plumbing.
  - Move response schemas to `app/schemas/`.

- [ ] **#14 — No `get_db()` FastAPI dependency** (`app/database.py`)
  - Any route needing a DB session would have to use `with session() as db:` inline, bypassing FastAPI's DI system and making overrides in tests awkward.
  - Add a standard generator dependency:
    ```python
    def get_db() -> Generator[Session, None, None]:
        with session() as db:
            yield db
    ```
    Inject via `Depends(get_db)`.

- [ ] **#15 — `status` field typed as plain `str`** (`app/routes/base.py`)
  - `HealthResponse.status: str` accepts any string. Constrain it to known values:
    ```python
    from typing import Literal
    status: Literal["ok", "error"]
    ```
    This improves validation, OpenAPI schema output, and type-checker guarantees.

- [ ] **#16 — `JWT_ALGORITHM` constant in wrong module** (`app/config.py`)
  - `JWT_ALGORITHM = "HS256"` is not configuration — it never varies at runtime. It belongs as a private constant in `app/security/tokens.py` where it is used, not in the application settings module.

---

## Low / Code Quality

- [ ] **#17 — Old-style `Depends()` default not compatible with Pylance strict** (`app/security/dependencies.py`)
  - `token: str = Depends(oauth2_scheme)` is the deprecated form. Pylance strict cannot infer types correctly with it.
  - Use the `Annotated` form:
    ```python
    token: Annotated[str, Depends(oauth2_scheme)]
    ```

- [ ] **#18 — `engine()` missing return type annotation** (`app/database.py`)
  - The `engine()` function has no return type. Pylance strict will flag this.
  - Annotate as `-> Engine`.

- [ ] **#19 — `decode_access_token` returns untyped `dict`** (`app/security/tokens.py`)
  - `-> dict` is flagged as partially unknown under Pylance strict.
  - Use `-> dict[str, Any]` at minimum, or define a `TypedDict` for the JWT payload structure (`sub`, `exp`, `iat`).

- [ ] **#20 — `sys.path` manipulation in test config** (`tests/conftest.py`)
  - Mutating `sys.path` is a sign the package is not installed in the virtual environment. This is a code smell in a properly configured project.
  - Add a `[build-system]` table to `pyproject.toml` (e.g. using `hatchling`) and ensure `uv sync` installs the project itself in editable mode. The path hack can then be removed.

- [ ] **#21 — `os.environ` mutation in tests instead of `monkeypatch`** (`tests/conftest.py`)
  - Setting `os.environ` directly and manually calling `cache_clear()` is fragile and not safe under test parallelism.
  - Use pytest's `monkeypatch.setenv()` fixture, which reverts changes automatically after each test.

- [ ] **#22 — Missing `iat` (issued-at) claim in JWT payload** (`app/security/tokens.py`)
  - The payload only sets `sub` and `exp`. The `iat` claim is part of RFC 7519, useful for auditing, debugging, and expected by some JWT consumers.
  - Add `"iat": datetime.now(UTC)` to the payload.

- [ ] **#23 — Wrong HTTP status code for non-HTTPS requests** (`app/middleware/https.py`)
  - `403 Forbidden` means "authenticated but not authorised," which misleads API consumers into thinking it is a permissions problem.
  - Use `400 Bad Request` or `421 Misdirected Request` instead.

- [ ] **#24 — `pyproject.toml` still has scaffold placeholder description**
  - `description = "Add your description here"` was never updated from `uv init` output.

- [ ] **#25 — No linter, type-checker, or test configuration in `pyproject.toml`**
  - There are no `[tool.pytest.ini_options]`, `[tool.pyright]`, or `[tool.ruff]` sections.
  - The dev dependency group is also missing `ruff`, `pyright`, and `pytest-cov`.
  - As a starter template, this should ship with guardrails in place.

- [ ] **#26 — Test pre-window tolerance is logically wrong** (`tests/services/test_datetime_service.py`)
  - `assert window_start - tolerance <= parsed` allows the returned datetime to be up to 2 seconds *before* the test started, which is impossible. The lower bound weakens the test for no reason.
  - Remove the tolerance from the lower bound: `assert window_start <= parsed <= window_end + tolerance`.

---

## Summary

| # | Severity | File | Issue |
|---|---|---|---|
| 1 | Critical | `security/authenticate.py` | Timing-attack-vulnerable credential comparison |
| 2 | Critical | `routes/auth.py` | No rate limiting on login endpoint |
| 3 | Critical | `middleware/https.py` | Breaks behind reverse proxy; no `X-Forwarded-Proto` support |
| 4 | High | `config.py` | Secrets stored as `str` not `SecretStr` |
| 5 | High | `database.py` | `declarative_base()` deprecated in SQLAlchemy 2.0 |
| 6 | High | `database.py` | `future=True` is a no-op in SQLAlchemy 2.x |
| 7 | High | `database.py` | Session not rolled back on exception |
| 8 | High | `services/local_datetime.py` | Naive datetime returned from API |
| 9 | High | `main.py` | API version hardcoded, will drift from `pyproject.toml` |
| 10 | Medium | `routes/*.py` | Class-based route pattern is non-idiomatic |
| 11 | Medium | `security/settings.py` | Redundant indirection layer |
| 12 | Medium | `startup.py` | Unnecessary factory function pattern |
| 13 | Medium | `routes/base.py` | Response schemas in wrong layer |
| 14 | Medium | `database.py` | No `get_db()` FastAPI dependency |
| 15 | Medium | `routes/base.py` | `status: str` should be `Literal` or `Enum` |
| 16 | Medium | `config.py` | `JWT_ALGORITHM` constant in wrong module |
| 17 | Low | `security/dependencies.py` | Old-style `Depends()` not Pylance strict-compatible |
| 18 | Low | `database.py` | `engine()` missing return type |
| 19 | Low | `security/tokens.py` | `decode_access_token` returns untyped `dict` |
| 20 | Low | `tests/conftest.py` | `sys.path` mutation; package not installed editably |
| 21 | Low | `tests/conftest.py` | `os.environ` mutation instead of `monkeypatch` |
| 22 | Low | `security/tokens.py` | Missing `iat` JWT claim |
| 23 | Low | `middleware/https.py` | `403` semantically wrong for protocol mismatch |
| 24 | Low | `pyproject.toml` | Scaffold placeholder description not updated |
| 25 | Low | `pyproject.toml` | No linter/type-checker/pytest config sections |
| 26 | Low | `tests/services/test_datetime_service.py` | Lower-bound tolerance weakens the datetime test |
