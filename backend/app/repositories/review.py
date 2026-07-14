from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.review import Review
from app.models.finding import ReviewFinding, PullRequestReview
from app.repositories.base import BaseRepository

class ReviewRepository(BaseRepository[Review]):
    def get_multi_by_repository(
        self, db: Session, *, repository_id: int, skip: int = 0, limit: int = 100
    ) -> List[Review]:
        return (
            db.query(Review)
            .filter(Review.repository_id == repository_id)
            .order_by(Review.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_latest_by_repository(self, db: Session, *, repository_id: int) -> Optional[Review]:
        return (
            db.query(Review)
            .filter(Review.repository_id == repository_id)
            .order_by(Review.created_at.desc())
            .first()
        )

    def create_finding(self, db: Session, *, finding_in: dict) -> ReviewFinding:
        db_obj = ReviewFinding(**finding_in)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_findings_by_review(self, db: Session, *, review_id: int) -> List[ReviewFinding]:
        return (
            db.query(ReviewFinding)
            .filter(ReviewFinding.review_id == review_id)
            .all()
        )

    def create_pr_review(self, db: Session, *, pr_in: dict) -> PullRequestReview:
        db_obj = PullRequestReview(**pr_in)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_pr_review_by_id(self, db: Session, *, pr_id: int) -> Optional[PullRequestReview]:
        return db.query(PullRequestReview).filter(PullRequestReview.id == pr_id).first()

review_repo = ReviewRepository(Review)
