"""OrbitalDB API entry point.

This is the first backend foundation. Database provisioning and customer data
operations will be added behind authenticated service boundaries in later steps.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="OrbitalDB API",
    description="Cloud database and developer platform API.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[],
    allow_credentials=True,
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/", tags=["Platform"])
def root() -> dict[str, str]:
    return {
        "service": "OrbitalDB",
        "status": "online",
        "api_version": "v1",
        "docs": "/docs",
    }


@app.get("/health", tags=["Platform"])
def health() -> dict[str, str | bool]:
    return {
        "ok": True,
        "service": "OrbitalDB API",
        "version": "0.1.0",
    }


@app.get("/api/v1/status", tags=["Platform"])
def api_status() -> dict[str, str]:
    return {
        "platform": "OrbitalDB",
        "api": "v1",
        "stage": "foundation",
    }
