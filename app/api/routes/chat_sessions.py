from fastapi import APIRouter, Depends,HTTPException
import uuid
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.chat_session import ChatSession
from app.schemas.chat_session import (
    ChatSessionCreate,
    ChatSessionResponse
)


router = APIRouter(
    prefix="/chat/sessions",
    tags=["Chat Sessions"]
)


@router.post(
    "",
    response_model=ChatSessionResponse
)
def create_chat_session(
    request: ChatSessionCreate,
    db: Session = Depends(get_db)
):

    session = ChatSession(
        title=request.title
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return ChatSessionResponse(
        id=str(session.id),
        title=session.title,
        created_at=session.created_at.isoformat()
    )


@router.get("")
def get_chat_sessions(
    db: Session = Depends(get_db)
):

    statement = (
        select(ChatSession)
        .order_by(ChatSession.created_at.desc())
    )

    sessions = db.execute(statement).scalars().all()

    return [
        {
            "id": str(session.id),
            "title": session.title,
            "created_at": session.created_at.isoformat()
        }
        for session in sessions
    ]
@router.delete("/{session_id}")
def delete_chat_session(
    session_id: uuid.UUID,
    db: Session = Depends(get_db)
):

    session = db.get(
        ChatSession,
        session_id
    )

    if not session:
        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )

    db.delete(session)
    db.commit()

    return {
        "message": "Chat session deleted successfully",
        "session_id": str(session_id)
    }