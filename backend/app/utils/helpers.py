import os
import uuid
from pathlib import Path

from app.core.config import UPLOAD_DIR


def ensure_upload_dir() -> Path:
    path = Path(UPLOAD_DIR)
    path.mkdir(parents=True, exist_ok=True)
    return path


def safe_filename(name: str) -> str:
    base = os.path.basename(name or "document.pdf")
    return base.replace("..", "").replace("/", "").replace("\\", "") or "document.pdf"


def thread_upload_path(thread_id: str, filename: str) -> Path:
    ensure_upload_dir()
    unique = f"{uuid.uuid4().hex}_{safe_filename(filename)}"
    thread_dir = Path(UPLOAD_DIR) / thread_id
    thread_dir.mkdir(parents=True, exist_ok=True)
    return thread_dir / unique
