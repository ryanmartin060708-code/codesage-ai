from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_admin
from app.models.user import User
from app.models.repository import Repository
from app.models.review import Review
from app.models.finding import ReviewFinding
from app.models.audit import AuditLog
from app.schemas.admin import SystemStatsResponse, AuditLogResponse
from app.schemas.user import UserResponse
from app.repositories.user import user_repo

router = APIRouter()

@router.get("/stats", response_model=SystemStatsResponse)
def read_system_stats(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    total_users = db.query(User).count()
    total_repos = db.query(Repository).count()
    total_reviews = db.query(Review).count()
    total_findings = db.query(ReviewFinding).count()

    return {
        "total_users": total_users,
        "total_repositories": total_repos,
        "total_reviews": total_reviews,
        "total_findings": total_findings
    }

@router.get("/users", response_model=List[UserResponse])
def read_users(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    return user_repo.get_multi(db)

@router.delete("/users/{user_id}", response_model=UserResponse)
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    if user_id == current_admin.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot delete their own profile."
        )

    user = user_repo.get(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user_repo.remove(db, id=user_id)
    
    # Audit log
    audit = AuditLog(
        user_id=current_admin.id,
        action="delete_user",
        details=f"Admin deleted user profile {user.email} (ID: {user_id})"
    )
    db.add(audit)
    db.commit()

    return user

@router.get("/audit-logs", response_model=List[AuditLogResponse])
def read_audit_logs(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    return (
        db.query(AuditLog)
        .order_by(AuditLog.created_at.desc())
        .limit(100)
        .all()
    )
