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
- PostgreSQL for platform metadata and customer databases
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

## Delivery status

The repository currently contains the initial API foundation only. Database provisioning, customer authentication, storage, mailboxes, billing and production infrastructure are not yet implemented. They will be delivered in verified stages.
