# OrbitalDB

OrbitalDB is being built as a cloud developer platform where teams can provision and manage their own databases and use shared platform services.

## Planned platform capabilities

- Managed PostgreSQL projects and database lifecycle
- API keys, endpoint management, documentation and webhooks
- Authentication, teams and access control
- Object storage and serverless functions
- Developer email and mailbox services
- Usage metering, plans, billing and an operations console

## Technology foundation

- Python and FastAPI for backend services
- SQLAlchemy for platform metadata persistence
- PostgreSQL for production platform metadata and customer databases
- SQLite only as a convenient local development fallback
- Redis for caching and background jobs (planned)
- Next.js for the developer dashboard (planned)
- Cloudflare for DNS, edge delivery and security (planned)

## Backend quick start

From the `backend` directory:

```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `/docs` for interactive API documentation and `/health` for the service health check.

## Project registry and provisioning

The protected project endpoints are under `/api/v1/projects`:

- `POST /api/v1/projects` — create a project
- `GET /api/v1/projects` — list projects
- `GET /api/v1/projects/{project_id}` — retrieve a project
- `DELETE /api/v1/projects/{project_id}` — delete a project record

Project management requires the `X-Platform-Admin-Key` request header and server-side `ORBITALDB_ADMIN_KEY`. Never put this key in frontend code. Customer authentication and per-user project permissions are not implemented yet.

To enable actual customer database creation, configure `PROVISIONING_DATABASE_URL` as a private PostgreSQL administration DSN. The provisioner creates a separate database with a UUID-derived, safely quoted identifier. Without this setting, projects remain in `awaiting_infrastructure`; the API does not pretend that a database exists.

Before deploying this schema change to an existing metadata database, run `backend/migrations/0002_project_database_name.sql` once. The admin DSN must have permission to create databases. Keep all database URLs in deployment secrets, never in Git.

Set `DATABASE_URL` to the metadata database URL, for example:

```text
postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE
```

## Delivery status

Implemented: FastAPI service, SQLAlchemy metadata layer, protected project registry endpoints, opt-in PostgreSQL database creation, and GitHub Actions backend checks.

Not yet implemented: customer login, scoped permissions, customer database credentials and connection pooling, database deletion lifecycle, backups, storage, mailboxes, billing, dashboard, and production infrastructure. A successful GitHub check validates code syntax and API route registration; it does not mean a live PostgreSQL cluster is configured.
