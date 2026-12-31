"""Safe, opt-in PostgreSQL database provisioning."""
from uuid import UUID

import psycopg
from psycopg import sql

from app.config import PROVISIONING_DATABASE_URL


def provision_database(project_id: str) -> str | None:
    """Create one isolated database for a project, or return None if not configured.

    The admin DSN is server-side only. Database identifiers are generated from
    the platform UUID and quoted as SQL identifiers; user input is never used
    as a database name.
    """
    if not PROVISIONING_DATABASE_URL:
        return None

    safe_id = UUID(project_id).hex
    database_name = f"orbitaldb_{safe_id}"
    with psycopg.connect(PROVISIONING_DATABASE_URL, autocommit=True) as connection:
        exists = connection.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s", (database_name,)
        ).fetchone()
        if not exists:
            connection.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name))
            )
    return database_name
