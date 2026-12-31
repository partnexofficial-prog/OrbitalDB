"""Runtime configuration for OrbitalDB."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./orbitaldb_dev.db")
PLATFORM_ADMIN_KEY = os.getenv("ORBITALDB_ADMIN_KEY", "")
