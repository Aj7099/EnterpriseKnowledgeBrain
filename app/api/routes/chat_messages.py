import uuid

from fastapi import (
    APIRouter,
    Depends,
    HTTPException
)

from sqlalchemy.orm import Session

from app.core.database import get_db

from app.models import (
    ChatSession,
    ChatMessage
)

from app.schemas.chat_message import (
    SendMessageRequest
)

from app.services.llm_service import (
    generate_answer
)

from app.services.embedding_service import (
    generate_embedding
)

from app.services.vector_search_service import (
    search_similar_chunks
)


router = APIRouter(
    prefix="/chat-messages",
    tags=["Chat Messages"]
)


# =============================================
# GET CHAT MESSAGES
# =============================================

@router.get("/{session_id}")
def get_chat_messages(
    session_id: uuid.UUID,
    db: Session = Depends(get_db)
):

    try:

        session = db.get(
            ChatSession,
            session_id
        )

        if not session:
            raise HTTPException(
                status_code=404,
                detail="Chat session not found"
            )

        messages = (
            db.query(ChatMessage)
            .filter(
                ChatMessage.session_id == session_id
            )
            .order_by(
                ChatMessage.created_at
            )
            .all()
        )

        return {
            "session_id": str(session.id),
            "title": session.title,
            "messages": [
                {
                    "id": str(message.id),
                    "role": message.role,
                    "content": message.content,
                    "created_at": (
                        message.created_at.isoformat()
                        if message.created_at
                        else None
                    )
                }
                for message in messages
            ]
        }

    except HTTPException:
        raise

    except Exception as error:

        print(
            "========== GET CHAT MESSAGES ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "============================================="
        )

        raise HTTPException(
            status_code=500,
            detail="Failed to load chat messages"
        )


# =============================================
# SEND CHAT MESSAGE
# =============================================

@router.post("/send")
async def send_message(
    request: SendMessageRequest,
    db: Session = Depends(get_db)
):

    print()
    print(
        "============================================="
    )
    print(
        "NEW CHAT MESSAGE REQUEST"
    )
    print(
        "SESSION ID:",
        request.session_id
    )
    print(
        "QUESTION:",
        request.question
    )
    print(
        "============================================="
    )


    # ---------------------------------
    # STEP 1: CHECK CHAT SESSION
    # ---------------------------------

    session = db.get(
        ChatSession,
        request.session_id
    )

    if not session:

        raise HTTPException(
            status_code=404,
            detail="Chat session not found"
        )


    # ---------------------------------
    # STEP 2: SAVE USER MESSAGE
    # ---------------------------------

    try:

        user_message = ChatMessage(
            id=uuid.uuid4(),
            session_id=session.id,
            role="user",
            content=request.question
        )

        db.add(user_message)

        db.commit()

        db.refresh(user_message)

        print(
            "USER MESSAGE SAVED:",
            user_message.id
        )

    except Exception as error:

        db.rollback()

        print(
            "========== USER MESSAGE SAVE ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "============================================="
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to save user message: "
                f"{str(error)}"
            )
        )


    # ---------------------------------
    # STEP 3: GENERATE QUESTION EMBEDDING
    # ---------------------------------

    try:

        print(
            "GENERATING QUESTION EMBEDDING..."
        )

        query_embedding = await generate_embedding(
            request.question
        )

        print(
            "EMBEDDING GENERATED."
        )
        print(
            "EMBEDDING DIMENSIONS:",
            len(query_embedding)
        )

    except Exception as error:

        print(
            "========== EMBEDDING ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "====================================="
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to generate question embedding: "
                f"{str(error)}"
            )
        )


    # ---------------------------------
    # STEP 4: SEMANTIC VECTOR SEARCH
    # ---------------------------------

    try:

        print(
            "SEARCHING KNOWLEDGE BASE..."
        )

        search_results = search_similar_chunks(
            db=db,
            query_embedding=query_embedding,
            top_k=5,
            min_similarity=0.70
        )

        print(
            "SEARCH RESULTS FOUND:",
            len(search_results)
        )

    except Exception as error:

        print(
            "========== VECTOR SEARCH ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "========================================="
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Document search failed: "
                f"{str(error)}"
            )
        )


    # ---------------------------------
    # STEP 5: HANDLE NO RELEVANT RESULTS
    # ---------------------------------

    if not search_results:

        print(
            "NO RELEVANT DOCUMENT RESULTS FOUND."
        )

        answer = (
            "I could not find this information "
            "in the provided documents."
        )

        try:

            ai_message = ChatMessage(
                id=uuid.uuid4(),
                session_id=session.id,
                role="assistant",
                content=answer
            )

            db.add(ai_message)

            db.commit()

            db.refresh(ai_message)

        except Exception as error:

            db.rollback()

            print(
                "========== AI MESSAGE SAVE ERROR =========="
            )
            print(
                "ERROR:",
                str(error)
            )
            print(
                "==========================================="
            )

            raise HTTPException(
                status_code=500,
                detail=(
                    "Failed to save AI message: "
                    f"{str(error)}"
                )
            )

        return {
            "session_id": str(session.id),

            "user_message": {
                "id": str(user_message.id),
                "role": user_message.role,
                "content": user_message.content,
                "created_at": (
                    user_message.created_at.isoformat()
                    if user_message.created_at
                    else None
                )
            },

            "assistant_message": {
                "id": str(ai_message.id),
                "role": ai_message.role,
                "content": ai_message.content,
                "created_at": (
                    ai_message.created_at.isoformat()
                    if ai_message.created_at
                    else None
                )
            },

            "sources": []
        }


    # ---------------------------------
    # STEP 6: BUILD RAG CONTEXT
    # ---------------------------------

    context_parts = []

    sources = []

    for result in search_results:

        chunk = result[0]

        file_name = result[1]

        distance_value = float(
            result[2]
        )

        similarity = (
            1.0 - distance_value
        )

        print(
            "SOURCE:",
            file_name
        )

        print(
            "SIMILARITY:",
            round(similarity, 4)
        )

        context_parts.append(
            f"""
SOURCE DOCUMENT:
{file_name}

CONTENT:
{chunk.chunk_text}
"""
        )

        sources.append(
            {
                "chunk_id": str(chunk.id),

                "document_id": str(
                    chunk.document_id
                ),

                "document": file_name,

                "similarity": round(
                    similarity,
                    4
                )
            }
        )


    context = "\n\n---\n\n".join(
        context_parts
    )

    print(
        "CONTEXT LENGTH:",
        len(context)
    )


    # ---------------------------------
    # STEP 7: GENERATE AI ANSWER
    # ---------------------------------

    try:

        print()
        print(
            "GENERATING AI ANSWER..."
        )

        answer = await generate_answer(
            question=request.question,
            context=context
        )

        print(
            "AI ANSWER RECEIVED."
        )

        print(
            "ANSWER LENGTH:",
            len(answer)
        )

        print(
            "ANSWER:",
            answer
        )

        if not answer:

            answer = (
                "I could not generate an answer "
                "from the provided documents."
            )

    except Exception as error:

        print(
            "========== AI ANSWER ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "====================================="
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to generate AI answer: "
                f"{str(error)}"
            )
        )


    # ---------------------------------
    # STEP 8: SAVE AI RESPONSE
    # ---------------------------------

    try:

        ai_message = ChatMessage(
            id=uuid.uuid4(),
            session_id=session.id,
            role="assistant",
            content=answer
        )

        db.add(ai_message)

        db.commit()

        db.refresh(ai_message)

        print(
            "AI MESSAGE SAVED:",
            ai_message.id
        )

    except Exception as error:

        db.rollback()

        print(
            "========== AI MESSAGE SAVE ERROR =========="
        )
        print(
            "ERROR TYPE:",
            type(error).__name__
        )
        print(
            "ERROR:",
            str(error)
        )
        print(
            "==========================================="
        )

        raise HTTPException(
            status_code=500,
            detail=(
                "Failed to save AI response: "
                f"{str(error)}"
            )
        )


    # ---------------------------------
    # STEP 9: RETURN RESPONSE
    # ---------------------------------

    response_data = {
        "session_id": str(session.id),

        "user_message": {
            "id": str(user_message.id),
            "role": user_message.role,
            "content": user_message.content,
            "created_at": (
                user_message.created_at.isoformat()
                if user_message.created_at
                else None
            )
        },

        "assistant_message": {
            "id": str(ai_message.id),
            "role": ai_message.role,
            "content": ai_message.content,
            "created_at": (
                ai_message.created_at.isoformat()
                if ai_message.created_at
                else None
            )
        },

        "sources": sources
    }

    print(
        "CHAT RESPONSE RETURNED SUCCESSFULLY."
    )
    print(
        "============================================="
    )

    return response_data