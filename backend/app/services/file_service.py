# backend/app/services/file_service.py
import os
import uuid
from typing import Tuple
from fastapi import UploadFile, HTTPException
from starlette.datastructures import UploadFile as UploadFileType
from app.core.crypto import encrypt_bytes

# Allowed mimetypes
ALLOWED_MIMETYPES = {
    "application/pdf",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
}

MAX_FILE_BYTES = 5 * 1024 * 1024  # 5 MB


def validate_resume_file(file: UploadFileType) -> None:
    """
    Raise HTTPException if file invalid.
    """
    if file.content_type not in ALLOWED_MIMETYPES:
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF/DOC/DOCX allowed.")
    # Note: UploadFile does not expose size before reading; we check after reading bytes.

def save_encrypted_upload(file: UploadFile, dest_dir: str, filename_prefix: str = "") -> Tuple[str, int]:
    """
    Reads UploadFile, validates size, encrypts and writes to disk.
    Returns (saved_relative_path, size_bytes)
    """
    os.makedirs(dest_dir, exist_ok=True)

    contents = file.file.read()
    size = len(contents)
    if size == 0:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")
    if size > MAX_FILE_BYTES:
        raise HTTPException(status_code=400, detail=f"File too large. Max {MAX_FILE_BYTES // (1024*1024)} MB.")

    encrypted = encrypt_bytes(contents)

    # safe filename
    safe_name = f"{filename_prefix}_{uuid.uuid4().hex}_{os.path.basename(file.filename)}"
    save_path = os.path.join(dest_dir, safe_name)

    # write bytes
    with open(save_path, "wb") as f:
        f.write(encrypted)

    # return relative path (store in DB) and original size
    return save_path, size
