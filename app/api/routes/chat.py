from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.chat import ChatRequest
from app.services.embedding_service import generate_embedding
from app.services.vector_search_service import search_similar_chunks
from app.services.llm_service import generate_answer


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


@router.post("")
async def chat(
    request: ChatRequest,
    db: Session = Depends(get_db)
):

    # 1. Generate embedding for the question
    query_embedding = await generate_embedding(
        request.question
    )

    # 2. Search for relevant chunks
    results = search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=request.top_k,
        min_similarity=request.min_similarity
    )

    # 3. No results
    if not results:
        return {
            "question": request.question,
            "answer": (
                "I could not find this information "
                "in the provided documents."
            ),
            "sources": []
        }

    # 4. Build context for Llama 3
    context_parts = []

    for index, result in enumerate(results, start=1):

        chunk = result[0]
        file_name = result[1]
        distance = result[2]

        context_parts.append(
            f"""
SOURCE {index}
DOCUMENT: {file_name}

{chunk.chunk_text}
"""
        )

    context = "\n".join(context_parts)

    # 5. Generate answer
    answer = await generate_answer(
        question=request.question,
        context=context
    )

    # 6. Build source information
    sources = []

    for result in results:

        chunk = result[0]
        file_name = result[1]
        distance = float(result[2])

        similarity = max(
            0.0,
            1.0 - distance
        )

        sources.append({
            "document": file_name,
            "chunk_id": str(chunk.id),
            "document_id": str(chunk.document_id),
            "similarity": round(similarity, 4),
            "text": chunk.chunk_text
        })

    return {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }