from datetime import datetime

from pydantic import BaseModel


class PDFUploadResponse(BaseModel):
    message: str
    document_id: int
    file_name: str
    thread_id: str


class DocumentResponse(BaseModel):
    id: int
    thread_id: str
    file_name: str
    uploaded_at: datetime

    class Config:
        from_attributes = True
