# py-fastapi-saas-starter

[![CI](https://github.com/getSafiq/py-fastapi-saas-starter/actions/workflows/ci.yml/badge.svg)](https://github.com/getSafiq/py-fastapi-saas-starter/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg)](https://www.python.org/downloads/)

A **production-ready multi-tenant SaaS backend starter** built with **FastAPI**, **SQLAlchemy 2.0**, **Alembic migrations**, **JWT/OAuth2 authentication**, **Role-Based Access Control (RBAC)**, **sliding-window rate limiting**, tenant-scoped **audit logging**, and **Docker Compose** with PostgreSQL 16.

---

## Why / Benefits

- **Strict tenant isolation from day one**: Every JWT embeds `tid` (tenant ID), and every query for users, projects, and audit logs is scoped by `tenant_id` so cross-tenant data leaks are structurally prevented.
- **Clean, reusable RBAC**: Four built-in roles (`owner`, `admin`, `member`, `viewer`) enforced via composable FastAPI `Depends(require_roles(...))` guards.
- **Real schema lifecycle**: Ships with Alembic configured for both SQLite (instant local dev) and PostgreSQL 16 (Docker & CI), tested automatically in CI.
- **Production ergonomics**: Scrypt salted password hashing (stdlib `hashlib.scrypt`), access + refresh JWTs, `X-Request-ID` tracing, `X-RateLimit-*` / `429 Retry-After` middleware, and structured JSON logs.

## Real-World Use Cases

- **B2B SaaS MVPs & client platforms**: Launch a multi-organization API with workspace sign-up, team invitations, permissions, and audit trails in hours instead of weeks.
- **Internal developer portals & control planes**: Secure team-scoped resources behind OAuth2 bearer tokens with per-client rate limiting.
- **Architecture blueprint**: Reference implementation of FastAPI dependency injection, SQLAlchemy 2.0 typing, and Alembic migrations.

## Who It's For

- Backend engineers and SaaS founders building B2B APIs in Python.
- Teams migrating from ad-hoc Flask/FastAPI scripts to a structured, testable multi-tenant architecture.

---

## Features

- **Multi-tenant registration** (`POST /api/v1/auth/register`) provisioning a Tenant + initial `OWNER`
- **OAuth2 password flow & JWT access/refresh tokens** (`POST /api/v1/auth/token`, `POST /api/v1/auth/refresh`)
- **RBAC guards** (`owner`, `admin`, `member`, `viewer`) across users, projects, and audit logs
- **Alembic migrations** (`alembic/versions/0001_initial_schema.py`) verified against PostgreSQL 16 in CI
- **Sliding-window rate limiter** emitting `X-RateLimit-Limit`, `X-RateLimit-Remaining`, and `429 Retry-After`
- **Tenant-scoped audit trail** recording tenant creation, user invitations, and project mutations

## Architecture

```mermaid
flowchart LR
    Client["Web / Mobile Client"] --> RL["RateLimitMiddleware\n(Sliding Window + 429)"]
    RL --> ReqID["X-Request-ID Middleware"]
    ReqID --> Auth["OAuth2 / JWT AuthContext\n(sub, tid, role)"]
    Auth --> RBAC["RBAC Guard\nrequire_roles(...)"]
    RBAC --> Routes["Tenant-Scoped FastAPI Routes\nusers | projects | audit-logs"]
    Routes --> DB[("PostgreSQL 16 / SQLite\nSQLAlchemy 2.0 + Alembic")]
```

## Quick Start

### Local Development (SQLite)

```bash
git clone https://github.com/getSafiq/py-fastapi-saas-starter.git
cd py-fastapi-saas-starter
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

alembic upgrade head
uvicorn saas_api.main:app --reload --port 8000
```

### Docker Compose (FastAPI + PostgreSQL 16)

```bash
docker compose up --build
```

Swagger UI is available at `http://localhost:8000/docs`.

## API Reference

| Method | Endpoint | Auth / Role | Description |
| ------ | -------- | ----------- | ----------- |
| `GET` | `/health` | Public | Liveness & DB connectivity check |
| `POST` | `/api/v1/auth/register` | Public | Create a new tenant and `owner` account |
| `POST` | `/api/v1/auth/token` | Public | OAuth2 password grant (supports `slug:email`) |
| `POST` | `/api/v1/auth/refresh` | Public | Exchange refresh token for fresh token pair |
| `GET` | `/api/v1/users/me` | Any authenticated | Return current user profile |
| `POST` | `/api/v1/users` | `owner`, `admin` | Create/invite a user in current tenant |
| `GET` | `/api/v1/users` | Any authenticated | List users in current tenant |
| `POST` | `/api/v1/projects` | `owner`, `admin`, `member` | Create a tenant-scoped project |
| `GET` | `/api/v1/projects` | Any authenticated | List projects in current tenant |
| `DELETE` | `/api/v1/projects/{id}` | `owner`, `admin` | Delete a project in current tenant |
| `GET` | `/api/v1/audit-logs` | `owner`, `admin` | View recent tenant audit events |

## Configuration

| Variable | Default | Description |
| -------- | ------- | ----------- |
| `SAAS_DATABASE_URL` | `sqlite:///./saas_dev.db` | SQLAlchemy URL (`postgresql+psycopg://...` in prod) |
| `SAAS_JWT_SECRET_KEY` | *(dev default)* | Secret key for signing JWTs (**must override in prod**) |
| `SAAS_ACCESS_TOKEN_EXPIRE_MINUTES` | `30` | Access token TTL in minutes |
| `SAAS_REFRESH_TOKEN_EXPIRE_MINUTES` | `10080` | Refresh token TTL (7 days) |
| `SAAS_RATE_LIMIT_REQUESTS` | `100` | Max requests per client per window |
| `SAAS_RATE_LIMIT_WINDOW_SECONDS` | `60` | Sliding window duration in seconds |

## Testing

```bash
pytest -v
ruff check .
ruff format --check .
```

## Project Structure

```text
py-fastapi-saas-starter/
├── alembic/
│   ├── env.py
│   └── versions/0001_initial_schema.py
├── src/saas_api/
│   ├── config.py         # Pydantic Settings
│   ├── db.py             # SQLAlchemy 2.0 engine & session factory
│   ├── logging_config.py # Structured JSON logging
│   ├── main.py           # FastAPI app factory, RBAC & endpoints
│   ├── models.py         # Tenant, User, Project, AuditLog ORM models
│   ├── rate_limit.py     # Sliding-window rate limit middleware
│   ├── schemas.py        # Pydantic v2 schemas
│   └── security.py       # Scrypt password hashing & JWT utilities
├── tests/
├── alembic.ini
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## Roadmap

- Redis-backed distributed rate limiter for multi-replica deployments
- API key management per tenant with scoped permissions
- Stripe webhook & billing plan quota enforcement

---

## Contributing

Contributions are warmly welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) and check out [`good first issue`](https://github.com/getSafiq/py-fastapi-saas-starter/labels/good%20first%20issue).

## License

MIT License — see [LICENSE](LICENSE).

## Author

**MD. Safiqul Islam Sumon** — Senior Software Developer (Dhaka, Bangladesh)
- GitHub: [github.com/getSafiq](https://github.com/getSafiq)
- LinkedIn: [linkedin.com/in/safiqul-islam-sumon](https://www.linkedin.com/in/safiqul-islam-sumon/)
