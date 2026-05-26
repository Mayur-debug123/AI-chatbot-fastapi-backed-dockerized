from pathlib import Path

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.document_model import Document
from app.services.rag_service import build_vector_store
from app.utils.constants import ALLOWED_PDF_EXTENSIONS, MAX_PDF_SIZE_BYTES
from app.utils.helpers import thread_upload_path, safe_filename


def ingest_pdf(
    db: Session,
    file_bytes: bytes,
    thread_id: str,
    filename: str,
) -> dict:
    if len(file_bytes) > MAX_PDF_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File exceeds {MAX_PDF_SIZE_BYTES // (1024 * 1024)}MB limit",
        )

    safe_name = safe_filename(filename)
    ext = Path(safe_name).suffix.lower()
    if ext not in ALLOWED_PDF_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")

    file_path = thread_upload_path(thread_id, safe_name)
    file_path.write_bytes(file_bytes)

    try:
        build_vector_store(thread_id, file_path)
    except Exception as exc:
        file_path.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"PDF processing failed: {exc}")

    doc = Document(
        thread_id=thread_id,
        file_name=safe_name,
        file_path=str(file_path),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    return {
        "message": "PDF uploaded and indexed",
        "document_id": doc.id,
        "file_name": doc.file_name,
        "thread_id": thread_id,
    }


def list_thread_documents(db: Session, thread_id: str) -> list[Document]:
    return (
        db.query(Document)
        .filter(Document.thread_id == thread_id)
        .order_by(Document.uploaded_at.desc())
        .all()
    )
