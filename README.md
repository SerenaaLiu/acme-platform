# acme-platform

Core backend services for the Acme Platform. Handles authentication, payments, and the public REST API.

## Stack

- Python 3.11
- Flask
- PostgreSQL (via SQLAlchemy)
- Redis (session store)

## Services

| Module | Description |
|--------|-------------|
| `src/auth/` | User authentication, session management |
| `src/payments/` | Charge creation, refunds, webhook delivery |
| `src/api/` | REST API routes |

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
flask run
```

## Known Issues

See open GitHub Issues for current bugs and tech debt items. We use labels:
- `bug` — confirmed production bugs
- `tech-debt` — cleanup and refactoring work
- `feature-flag` — stale flags ready for removal

## API Documentation

See `/docs/api/reference.md` for the REST API reference.

> Note: API docs are known to be out of date in several places. See inline warnings.
