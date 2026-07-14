from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.chat import ChatSession, ChatMessage
from app.repositories.base import BaseRepository

class ChatRepository(BaseRepository[ChatSession]):
    def get_sessions_by_repo(
        self, db: Session, *, repository_id: int, user_id: int
    ) -> List[ChatSession]:
        return (
            db.query(ChatSession)
            .filter(ChatSession.repository_id == repository_id, ChatSession.user_id == user_id)
            .order_by(ChatSession.created_at.desc())
            .all()
        )

    def create_session(self, db: Session, *, repository_id: int, user_id: int, title: str) -> ChatSession:
        db_obj = ChatSession(repository_id=repository_id, user_id=user_id, title=title)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def add_message(self, db: Session, *, session_id: int, role: str, content: str) -> ChatMessage:
        db_obj = ChatMessage(session_id=session_id, role=role, content=content)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def get_messages(self, db: Session, *, session_id: int) -> List[ChatMessage]:
        return (
            db.query(ChatMessage)
            .filter(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
            .all()
        )

chat_repo = ChatRepository(ChatSession)
