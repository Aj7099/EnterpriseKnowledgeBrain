from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.search import SearchRequest
from app.services.embedding_service import generate_embedding
from app.services.vector_search_service import search_similar_chunks


router = APIRouter(
    prefix="/search",
    tags=["Search"]
)


@router.post("")
async def search(
    request: SearchRequest,
    db: Session = Depends(get_db)
):

    query_embedding = await generate_embedding(
        request.question
    )

    results = search_similar_chunks(
        db=db,
        query_embedding=query_embedding,
        top_k=request.top_k,
        min_similarity=request.min_similarity
    )

    return {
        "question": request.question,
        "count": len(results),
        "results": [
            {
                "chunk_id": str(result[0].id),
                "document_id": str(result[0].document_id),
                "document": result[1],
                "similarity": round(
                    1.0 - float(result[2]),
                    4
                ),
                "text": result[0].chunk_text
            }
            for result in results
        ]
    }