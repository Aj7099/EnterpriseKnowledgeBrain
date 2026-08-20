import os
import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Document, DocumentChunk
from app.services.pdf_service import extract_text
from app.services.chunking_service import split_into_chunks
from app.services.embedding_service import generate_embedding


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


UPLOAD_DIR = "uploads"

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="File name is required"
        )

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    unique_filename = f"{uuid.uuid4()}_{file.filename}"

    file_path = os.path.join(
        UPLOAD_DIR,
        unique_filename
    )

    try:

        with open(file_path, "wb") as buffer:

            while chunk := await file.read(1024 * 1024):
                buffer.write(chunk)

        extracted_text = extract_text(file_path)

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the PDF"
            )

        chunks = split_into_chunks(
            extracted_text
        )

        document = Document(
            file_name=file.filename,
            file_path=file_path
        )

        db.add(document)

        db.flush()

        for chunk_text in chunks:

            embedding = await generate_embedding(
                chunk_text
            )

            document_chunk = DocumentChunk(
                document_id=document.id,
                chunk_text=chunk_text,
                embedding=embedding
            )

            db.add(document_chunk)

        db.commit()

        db.refresh(document)

        return {
            "id": str(document.id),
            "file_name": document.file_name,
            "chunks_created": len(chunks),
            "message": "Document uploaded successfully"
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception as e:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


@router.get("")
def get_documents(
    db: Session = Depends(get_db)
):

    documents = db.execute(
        select(Document)
        .order_by(Document.uploaded_date.desc())
    ).scalars().all()

    return {
        "count": len(documents),
        "documents": [
            {
                "id": str(document.id),
                "file_name": document.file_name,
                "uploaded_date": document.uploaded_date,
                "chunk_count": len(document.chunks)
            }
            for document in documents
        ]
    }


@router.get("/{document_id}")
def get_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db)
):

    document = db.get(
        Document,
        document_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {
        "id": str(document.id),
        "file_name": document.file_name,
        "uploaded_date": document.uploaded_date,
        "chunk_count": len(document.chunks),
        "chunks": [
            {
                "id": str(chunk.id),
                "text": chunk.chunk_text
            }
            for chunk in document.chunks
        ]
    }


@router.delete("/{document_id}")
def delete_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db)
):

    document = db.get(
        Document,
        document_id
    )

    if not document:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    db.delete(document)

    db.commit()

    return {
        "message": "Document deleted successfully",
        "document_id": str(document_id)
    }