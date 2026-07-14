from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base

class ReviewFinding(Base):
    __tablename__ = "review_findings"

    id = Column(Integer, primary key=True, index=True)
    review_id = Column(Integer, ForeignKey("reviews.id", ondelete="CASCADE"), nullable=False)
    filepath = Column(String, nullable=False)
    line_number = Column(Integer, nullable=True)
    category = Column(String, nullable=False)  # "security", "performance", "maintainability", "readability", "design", "solid", "testing", "documentation"
    severity = Column(String, nullable=False)  # "critical", "high", "medium", "low", "info"
    analyzer = Column(String, nullable=False)  # "static_bandit", "static_pylint", "static_eslint", "static_checkstyle", "static_semgrep", "ai"
    problem = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    recommendation = Column(Text, nullable=False)
    suggested_fix = Column(Text, nullable=True)

    review = relationship("Review", back_populates="findings")

class PullRequestReview(Base):
    __tablename__ = "pull_request_reviews"

    id = Column(Integer, primary key=True, index=True)
    repository_id = Column(Integer, ForeignKey("repositories.id", ondelete="CASCADE"), nullable=False)
    review_id = Column(Integer, ForeignKey("reviews.id", ondelete="SET NULL"), nullable=True)
    pull_request_number = Column(Integer, nullable=True)
    source_branch = Column(String, nullable=True)
    target_branch = Column(String, nullable=True)
    status = Column(String, default="pending", nullable=False)  # "pending", "completed", "failed"
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    review = relationship("Review", back_populates="pull_request_reviews")
