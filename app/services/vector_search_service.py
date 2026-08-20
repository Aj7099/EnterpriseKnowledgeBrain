from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DocumentChunk, Document


def search_similar_chunks(
    db: Session,
    query_embedding: list[float],
    top_k: int = 5,
    min_similarity: float = 0.70
):

    distance = DocumentChunk.embedding.cosine_distance(
        query_embedding
    )

    statement = (
        select(
            DocumentChunk,
            Document.file_name,
            distance.label("distance")
        )
        .join(
            Document,
            Document.id == DocumentChunk.document_id
        )
        .where(
            DocumentChunk.embedding.is_not(None)
        )
        .order_by(distance)
        .limit(top_k * 2)
    )

    results = db.execute(statement).all()

    filtered_results = []

    for result in results:

        chunk = result[0]
        file_name = result[1]
        distance_value = float(result[2])

        similarity = 1.0 - distance_value

        if similarity >= min_similarity:

            filtered_results.append(
                (
                    chunk,
                    file_name,
                    distance_value
                )
            )

        if len(filtered_results) >= top_k:
            break

    return filtered_results