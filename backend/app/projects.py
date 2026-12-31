"""Protected project registry and database provisioning endpoints.

These endpoints use a platform admin key until customer identity and scoped
project membership are implemented. Never expose the admin key in browser code.
"""
from fastapi import APIRouter, Depends, Header, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import PLATFORM_ADMIN_KEY
from app.database import Base, engine, get_db
from app.models import Project
from app.provisioning import provision_database
from app.schemas import ProjectCreate, ProjectRead

router = APIRouter(prefix="/projects", tags=["Projects"])
Base.metadata.create_all(bind=engine)


def require_platform_admin(x_platform_admin_key: str | None = Header(default=None)) -> None:
    if not PLATFORM_ADMIN_KEY:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Project management is locked until ORBITALDB_ADMIN_KEY is configured.",
        )
    if x_platform_admin_key is None or x_platform_admin_key != PLATFORM_ADMIN_KEY:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid platform key.")


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    _: None = Depends(require_platform_admin),
) -> Project:
    project = Project(name=payload.name, slug=payload.slug, region=payload.region)
    db.add(project)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="A project with this slug already exists.") from exc
    db.refresh(project)

    # Provisioning is deliberately disabled until a private PostgreSQL admin URL is configured.
    try:
        database_name = provision_database(project.id)
        if database_name:
            project.database_name = database_name
            project.status = "ready"
        else:
            project.status = "awaiting_infrastructure"
        db.commit()
        db.refresh(project)
    except Exception:
        db.rollback()
        project = db.get(Project, project.id)
        if project is not None:
            project.status = "provisioning_failed"
            db.commit()
            db.refresh(project)
    return project


@router.get("", response_model=list[ProjectRead])
def list_projects(
    db: Session = Depends(get_db),
    _: None = Depends(require_platform_admin),
) -> list[Project]:
    return list(db.scalars(select(Project).order_by(Project.created_at.desc())).all())


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(require_platform_admin),
) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    _: None = Depends(require_platform_admin),
) -> None:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    db.delete(project)
    db.commit()
