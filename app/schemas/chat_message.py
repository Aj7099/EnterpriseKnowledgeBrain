import uuid

from pydantic import BaseModel


class SendMessageRequest(BaseModel):
    session_id: uuid.UUID
    question: str