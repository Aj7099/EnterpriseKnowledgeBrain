from pydantic import BaseModel, Field


class SearchRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=2
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    min_similarity: float = Field(
        default=0.70,
        ge=0.0,
        le=1.0
    )