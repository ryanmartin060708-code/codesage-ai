from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ChatSessionCreate(BaseModel):
    repository_id: int
    title: str

class ChatSessionResponse(BaseModel):
    id: int
    repository_id: int
    user_id: int
    title: str
    created_at: datetime

    class Config:
        from_attributes = True

class ChatMessageCreate(BaseModel):
    content: str

class ChatMessageResponse(BaseModel):
    id: int
    session_id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True
