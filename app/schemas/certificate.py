from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, Any
from uuid import UUID
from datetime import datetime

class CertificateMetadata(BaseModel):
    organization_id: Optional[UUID] = None
    uploader_user_id: Optional[UUID] = None
    extra: Optional[dict[str, Any]] = None

class CertificateCreateResponse(BaseModel):
    id: UUID
    status: str

class CertificateOut(BaseModel):
    id: UUID
    organization_id: Optional[UUID] = None
    uploader_user_id: Optional[UUID] = None
    s3_key: Optional[str] = None
    file_hash: str
    ocr_text: Optional[str] = None
    metadata: Optional[dict[str, Any]] = None
    status: str
    blockchain_tx: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    presigned_url: Optional[str] = None

    class Config:
        from_attributes = True
