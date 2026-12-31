# OrbitalDB

OrbitalDB is being built as a cloud developer platform where teams can provision and manage their own databases and use shared platform services.

## Platform roadmap

- Managed PostgreSQL projects and database lifecycle
- API keys, endpoint management, documentation and webhooks
- Customer accounts, verification, recovery, Google sign-in, teams and access control
- Object storage and serverless functions
- Developer email and mailbox services
- Usage metering, plans, billing and an operations console

## Technology

- Python and FastAPI backend
- SQLAlchemy metadata persistence
- PostgreSQL for production metadata and customer databases
- SQLite local-development fallback
- Redis background jobs (planned)
- Static developer console in `dashboard/` (initial customer auth and project workspace)
- Cloudflare DNS, edge delivery and security (planned)

## Backend quick start

From `backend`:

```bash
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open `/docs` for interactive API documentation and `/health` for the health check.

## Customer authentication API

- `POST /api/v1/auth/register` — create an email/password account and send verification email
- `GET /api/v1/auth/verify-email?token=...` — verify email
- `POST /api/v1/auth/login` — sign in and receive a short-lived bearer token
- `POST /api/v1/auth/forgot-password` — request password reset instructions
- `POST /api/v1/auth/reset-password` — reset password using a time-limited token
- `POST /api/v1/auth/google` — sign in with a Google ID token
- `GET /api/v1/auth/me` — retrieve the signed-in account
- `POST /api/v1/account/projects` — create a project owned by the signed-in account
- `GET /api/v1/account/projects` — list only the signed-in account's projects
- `GET /api/v1/account/projects/{project_id}` — read an owned project
- `DELETE /api/v1/account/projects/{project_id}` — delete an owned project

Required server-side secrets/settings:
- `ORBITALDB_AUTH_SECRET` — long random signing secret
- `PUBLIC_API_URL` — public API base URL, without a trailing slash
- `SMTP_HOST`, `SMTP_PORT`, `SMTP_USERNAME`, `SMTP_PASSWORD`, `SMTP_FROM` — outbound verification and recovery email
- `GOOGLE_CLIENT_ID` — Google OAuth web client ID for Google sign-in

Never place secrets in frontend code or commit them to Git. Google sign-in verifies the ID token server-side; the web/mobile client must obtain the token using the configured Google OAuth client.

For an existing metadata database, apply migrations `0003_users.sql` and `0004_project_ownership.sql` in order before deploying these customer features. Migrations are manual and are not run automatically by the API.

## Project provisioning

The legacy `/api/v1/projects` registry endpoints remain protected by the temporary `X-Platform-Admin-Key` header. Customer-facing project routes use bearer authentication under `/api/v1/account/projects` and only return or modify projects owned by the signed-in user. The admin key must never be exposed in browser code.

Set `PROVISIONING_DATABASE_URL` to a private PostgreSQL administration DSN to enable separate customer database creation. Without it, project records remain in `awaiting_infrastructure`. Database identifiers are generated from UUIDs and safely quoted.

## Delivery status

Implemented in code: FastAPI service, project registry, opt-in PostgreSQL provisioner, email/password account registration and login, email verification and password recovery, Google ID-token verification, and bearer-token account lookup.

Still required before production: configured and tested SMTP, auth signing secret, Google OAuth client configuration, rate limiting and abuse controls, refresh-token/session revocation, MFA, database credentials/connection pooling, backups, storage, mailboxes, billing and live infrastructure. Passing CI validates the code checks; it does not mean these external services are configured or live.


## Developer console

The first browser console is in `dashboard/`. It supports email/password account creation and sign-in, and lists and creates projects using the customer-scoped API. It is a static site and can be deployed separately (for example, Cloudflare Pages with `dashboard` as the build output directory and no build command).

Configure the API service with `ORBITALDB_CORS_ORIGINS` set to the exact dashboard origin (for example, `https://console.example.com`). In the console, enter the deployed API base URL. Do not put server secrets or the platform admin key in the dashboard.

Before using customer project routes on an existing database, apply migrations `0003_users.sql` and `0004_project_ownership.sql` in numerical order. Project records without an owner remain visible only through the platform-admin routes.
