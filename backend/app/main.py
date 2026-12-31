"""OrbitalDB API entry point."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.auth import router as auth_router
from app.projects import router as projects_router\nfrom app.customer_projects import router as customer_projects_router\nfrom app.config import CORS_ORIGINS

app = FastAPI(
    title="OrbitalDB API",
    description="Cloud database and developer platform API.",
    version="0.4.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Content-Type", "Authorization", "X-Platform-Admin-Key"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(projects_router, prefix="/api/v1")\napp.include_router(customer_projects_router, prefix="/api/v1")


@app.get("/", tags=["Platform"])
def root() -> dict[str, str]:
    return {"service": "OrbitalDB", "status": "online", "api_version": "v1", "docs": "/docs"}


@app.get("/health", tags=["Platform"])
def health() -> dict[str, str | bool]:
    return {"ok": True, "service": "OrbitalDB API", "version": "0.4.0"}


@app.get("/api/v1/status", tags=["Platform"])
def api_status() -> dict[str, str]:
    return {"platform": "OrbitalDB", "api": "v1", "stage": "customer-project-api"}
