from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.review import Review
from app.models.audit import AuditLog
from app.repositories.repository import repository_repo
from app.repositories.review import review_repo
from app.schemas.review import ReviewResponse
from app.schemas.finding import ReviewFindingResponse
from app.workers.tasks import analyze_repository_task

router = APIRouter()

@router.post("/{repo_id}", response_model=ReviewResponse, status_code=status.HTTP_202_ACCEPTED)
def trigger_repository_review(
    repo_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    # Create pending review
    review = Review(
        repository_id=repo.id,
        status="pending"
    )
    db.add(review)
    db.commit()
    db.refresh(review)

    # Spawn background analysis worker task
    background_tasks.add_task(analyze_repository_task, review.id)

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="trigger_review",
        details=f"Triggered review for repo {repo.name} (Review ID: {review.id})"
    )
    db.add(audit)
    db.commit()

    return review

@router.get("/{id}", response_model=ReviewResponse)
def read_review(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = review_repo.get(db, id=id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
        
    # Check permission
    repo = repository_repo.get(db, id=review.repository_id)
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")
        
    return review

@router.get("/{id}/findings", response_model=List[ReviewFindingResponse])
def read_review_findings(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    review = review_repo.get(db, id=id)
    if not review:
        raise HTTPException(status_code=404, detail="Review not found")
        
    # Check permission
    repo = repository_repo.get(db, id=review.repository_id)
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")
        
    return review_repo.get_findings_by_review(db, review_id=id)
