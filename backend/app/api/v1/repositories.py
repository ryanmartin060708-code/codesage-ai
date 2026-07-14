from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import shutil
import os
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.repository import Repository
from app.models.audit import AuditLog
from app.repositories.repository import repository_repo
from app.repositories.review import review_repo
from app.schemas.repository import RepositoryCreate, RepositoryResponse
from app.schemas.review import ReviewResponse
from app.services.cloner import RepositoryCloner

router = APIRouter()

@router.get("/", response_model=List[RepositoryResponse])
def read_repositories(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return repository_repo.get_multi_by_owner(db, owner_id=current_user.id)

@router.post("/", response_model=RepositoryResponse, status_code=status.HTTP_201_CREATED)
def create_repository(
    repo_in: RepositoryCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Check if repository already registered by user
    existing = db.query(Repository).filter(
        Repository.owner_id == current_user.id,
        Repository.github_url == repo_in.github_url
    ).first()
    if existing:
        return existing

    # Clone the Git repo
    try:
        clone_meta = RepositoryCloner.clone(repo_in.github_url, owner_id=current_user.id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Failed to clone repository: {str(e)}"
        )

    db_obj = Repository(
        owner_id=current_user.id,
        name=clone_meta["name"],
        github_url=repo_in.github_url,
        local_path=clone_meta["local_path"],
        default_branch=clone_meta["default_branch"],
        main_language=clone_meta["main_language"]
    )
    
    db.add(db_obj)
    db.commit()
    db.refresh(db_obj)
    
    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="import_repository",
        details=f"Imported repository {db_obj.name}"
    )
    db.add(audit)
    db.commit()
    
    return db_obj

@router.get("/{id}", response_model=RepositoryResponse)
def read_repository(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")
    return repo

@router.delete("/{id}", response_model=RepositoryResponse)
def delete_repository(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    # Clean up local repository directory on disk
    if os.path.exists(repo.local_path):
        try:
            shutil.rmtree(repo.local_path)
        except Exception as e:
            # Log disk deletion warning, do not block DB drop
            pass

    repository_repo.remove(db, id=id)
    
    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="delete_repository",
        details=f"Deleted repository {repo.name}"
    )
    db.add(audit)
    db.commit()
    
    return repo

@router.get("/{id}/reviews", response_model=List[ReviewResponse])
def read_repository_reviews(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")
        
    return review_repo.get_multi_by_repository(db, repository_id=id)
