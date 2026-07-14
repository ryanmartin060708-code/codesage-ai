from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class SystemStatsResponse(BaseModel):
    total_users: int
    total_repositories: int
    total_reviews: int
    total_findings: int

class AuditLogResponse(BaseModel):
    id: int
    user_id: int
    action: str
    details: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True
