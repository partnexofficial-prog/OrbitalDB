"""Customer-owned project endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import current_user
from app.database import get_db
from app.models import Project, User
from app.provisioning import provision_database
from app.schemas import ProjectCreate, ProjectRead

router = APIRouter(prefix="/account/projects", tags=["Customer projects"])


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_customer_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
) -> Project:
    project = Project(
        owner_id=user.id,
        name=payload.name.strip(),
        slug=f"{payload.slug[:70].rstrip(chr(45))}-{user.id[:8]}",
        region=payload.region,
    )
    db.add(project)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Project could not be created with that name.") from exc
    db.refresh(project)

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
def list_customer_projects(
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
) -> list[Project]:
    return list(
        db.scalars(
            select(Project)
            .where(Project.owner_id == user.id)
            .order_by(Project.created_at.desc())
        ).all()
    )


@router.get("/{project_id}", response_model=ProjectRead)
def get_customer_project(
    project_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
) -> Project:
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.owner_id == user.id)
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return project


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_customer_project(
    project_id: str,
    db: Session = Depends(get_db),
    user: User = Depends(current_user),
) -> None:
    project = db.scalar(
        select(Project).where(Project.id == project_id, Project.owner_id == user.id)
    )
    if project is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    db.delete(project)
    db.commit()
