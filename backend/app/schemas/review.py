from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class ReviewResponse(BaseModel):
    id: int
    repository_id: int
    status: str
    commit_id: Optional[str] = None
    security_score: int
    quality_score: int
    maintainability_score: int
    testing_score: int
    overall_score: int
    created_at: datetime

    class Config:
        from_attributes = True

class PullRequestReviewCreate(BaseModel):
    pull_request_number: Optional[int] = None
    source_branch: Optional[str] = None
    target_branch: Optional[str] = None
    diff_content: str  # Paste raw git diff content

class PullRequestReviewResponse(BaseModel):
    id: int
    repository_id: int
    review_id: Optional[int] = None
    pull_request_number: Optional[int] = None
    source_branch: Optional[str] = None
    target_branch: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
