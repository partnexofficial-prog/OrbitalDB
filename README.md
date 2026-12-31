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

## Project registry

The first project registry endpoints are available under `/api/v1/projects`:

- `POST /api/v1/projects` — create a project
- `GET /api/v1/projects` — list projects
- `GET /api/v1/projects/{project_id}` — retrieve a project
- `DELETE /api/v1/projects/{project_id}` — delete a project

For safety, these management routes require the `X-Platform-Admin-Key` request header. Set `ORBITALDB_ADMIN_KEY` in the server environment before using them. Do not put this key in frontend code. Customer login and per-user project permissions are a later implementation stage; the admin key is not a substitute for customer authentication.

Set `DATABASE_URL` to a PostgreSQL SQLAlchemy URL for production, for example:

```text
postgresql+psycopg://USER:PASSWORD@HOST:5432/DATABASE
```

## Delivery status

Implemented: initial FastAPI service, SQLAlchemy metadata layer, project registry model and protected CRUD endpoints, plus a GitHub Actions backend check.

Not yet implemented: customer authentication, actual PostgreSQL instance provisioning, isolated customer database credentials, storage, mailboxes, billing and production infrastructure. Project registry records do not yet create separate PostgreSQL databases.
