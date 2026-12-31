"""Runtime configuration for OrbitalDB."""
import os

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./orbitaldb_dev.db")
PLATFORM_ADMIN_KEY = os.getenv("ORBITALDB_ADMIN_KEY", "")
PROVISIONING_DATABASE_URL = os.getenv("PROVISIONING_DATABASE_URL", "")

# Authentication secrets must be supplied through deployment secrets.
AUTH_SECRET_KEY = os.getenv("ORBITALDB_AUTH_SECRET", "")
AUTH_TOKEN_ISSUER = os.getenv("ORBITALDB_AUTH_ISSUER", "orbitaldb")
GOOGLE_CLIENT_ID = os.getenv("GOOGLE_CLIENT_ID", "")

SMTP_HOST = os.getenv("SMTP_HOST", "")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USERNAME = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
SMTP_FROM = os.getenv("SMTP_FROM", "")
SMTP_USE_SSL = os.getenv("SMTP_USE_SSL", "false").lower() == "true"
PUBLIC_API_URL = os.getenv("PUBLIC_API_URL", "")

# Comma-separated browser origins allowed to call the API.
CORS_ORIGINS = [origin.strip() for origin in os.getenv("ORBITALDB_CORS_ORIGINS", "").split(",") if origin.strip()]
