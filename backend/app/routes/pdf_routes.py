from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.dependencies.auth_dependency import get_current_user
from app.models.user_model import User
from app.schemas.pdf_schema import PDFUploadResponse, DocumentResponse
from app.services.conversation_service import get_owned_conversation
from app.services.pdf_service import ingest_pdf, list_thread_documents

router = APIRouter(prefix="/pdf", tags=["PDF"])


@router.post("/upload", response_model=PDFUploadResponse)
async def upload_pdf(
    thread_id: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_conversation(db, thread_id, current_user.id)

    file_bytes = await file.read()
    result = ingest_pdf(
        db=db,
        file_bytes=file_bytes,
        thread_id=thread_id,
        filename=file.filename or "document.pdf",
    )
    return PDFUploadResponse(**result)


@router.get("/{thread_id}", response_model=list[DocumentResponse])
def list_pdfs(
    thread_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    get_owned_conversation(db, thread_id, current_user.id)
    return list_thread_documents(db, thread_id)
