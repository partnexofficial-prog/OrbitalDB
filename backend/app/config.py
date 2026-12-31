"""Runtime configuration for OrbitalDB."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./orbitaldb_dev.db")
PLATFORM_ADMIN_KEY = os.getenv("ORBITALDB_ADMIN_KEY", "")
# This must be a dedicated PostgreSQL administration connection, never exposed to clients.
PROVISIONING_DATABASE_URL = os.getenv("PROVISIONING_DATABASE_URL", "")
