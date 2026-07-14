from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.repositories.chat import chat_repo
from app.repositories.repository import repository_repo
from app.schemas.chat import (
    ChatSessionCreate,
    ChatSessionResponse,
    ChatMessageCreate,
    ChatMessageResponse
)
from app.ai import rag_service

router = APIRouter()

@router.get("/sessions/{repo_id}", response_model=List[ChatSessionResponse])
def read_chat_sessions(
    repo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=repo_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")
        
    return chat_repo.get_sessions_by_repo(db, repository_id=repo_id, user_id=current_user.id)

@router.post("/sessions", response_model=ChatSessionResponse, status_code=status.HTTP_201_CREATED)
def create_chat_session(
    session_in: ChatSessionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    repo = repository_repo.get(db, id=session_in.repository_id)
    if not repo:
        raise HTTPException(status_code=404, detail="Repository not found")
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    return chat_repo.create_session(
        db,
        repository_id=session_in.repository_id,
        user_id=current_user.id,
        title=session_in.title
    )

@router.get("/sessions/{session_id}/messages", response_model=List[ChatMessageResponse])
def read_session_messages(
    session_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = chat_repo.get(db, id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
    
    # Check permissions
    repo = repository_repo.get(db, id=session.repository_id)
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    return chat_repo.get_messages(db, session_id=session_id)

@router.post("/sessions/{session_id}/messages", response_model=ChatMessageResponse)
def create_session_message(
    session_id: int,
    message_in: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    session = chat_repo.get(db, id=session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Chat session not found")
        
    repo = repository_repo.get(db, id=session.repository_id)
    if repo.owner_id != current_user.id and current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Not enough privileges")

    # Save user message
    user_msg = chat_repo.add_message(db, session_id=session_id, role="user", content=message_in.content)

    # Retrieve conversation history
    past_messages = chat_repo.get_messages(db, session_id=session_id)
    history = []
    # Limit message context for RAG
    for m in past_messages[-6:]:
        history.append({
            "role": m.role,
            "content": m.content
        })

    # Query RAG answers
    try:
        reply_content = rag_service.answer_query(
            repo_id=repo.id,
            repo_name=repo.name,
            query=message_in.content,
            history=history[:-1] # exclude current message since we passed it in query
        )
    except Exception as e:
        reply_content = f"Error querying repository context: {str(e)}"

    # Save assistant answer
    assistant_msg = chat_repo.add_message(db, session_id=session_id, role="assistant", content=reply_content)

    return assistant_msg
