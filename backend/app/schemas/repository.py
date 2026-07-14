from pydantic import BaseModel, HttpUrl, field_validator
from datetime import datetime
from typing import Optional

class RepositoryCreate(BaseModel):
    github_url: str

    @field_validator('github_url')
    @classmethod
    def validate_github_url(cls, v: str) -> str:
        if not v.startswith(('http://', 'https://', 'git@')):
            raise ValueError('Invalid repository URL structure')
        return v

class RepositoryResponse(BaseModel):
    id: int
    owner_id: int
    name: str
    github_url: str
    default_branch: str
    main_language: Optional[str] = None
    created_at: datetime
    last_analyzed_at: Optional[datetime] = None

    class Config:
        from_attributes = True
