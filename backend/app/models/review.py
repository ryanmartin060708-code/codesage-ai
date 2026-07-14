from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    status = Column(String, default="pending", nullable=False)  # "pending", "running", "completed", "failed"
    commit_id = Column(String, nullable=True)
    
    # Scores (0-100)
    security_score = Column(Integer, default=0, nullable=False)
    quality_score = Column(Integer, default=0, nullable=False)
    maintainability_score = Column(Integer, default=0, nullable=False)
    testing_score = Column(Integer, default=0, nullable=False)
    overall_score = Column(Integer, default=0, nullable=False)
    
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    repository = relationship("Repository", back_populates="reviews")
    findings = relationship("ReviewFinding", back_populates="review", cascade="all, delete-orphan")
    pull_request_reviews = relationship("PullRequestReview", back_populates="review", cascade="all, delete-orphan")
