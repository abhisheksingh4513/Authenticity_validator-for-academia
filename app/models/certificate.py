from __future__ import annotations
import uuid
from sqlalchemy import String, DateTime, ForeignKey, Enum, Text, JSON
from datetime import datetime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.sql import func
import enum
from app.db.session import Base

class CertificateStatus(str, enum.Enum):
    queued = "queued"
    processing = "processing"
    verified = "verified"
    failed = "failed"

class Certificate(Base):
    __tablename__ = "certificates"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    organization_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("organizations.id", ondelete="SET NULL"), nullable=True)
    uploader_user_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    s3_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    file_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    ocr_text: Mapped[str | None] = mapped_column(Text, nullable=True)
    # 'metadata' attribute name is reserved by SQLAlchemy Declarative; map column name 'metadata' to attribute 'meta'
    meta: Mapped[dict | None] = mapped_column('metadata', JSON, nullable=True)

    status: Mapped[CertificateStatus] = mapped_column(Enum(CertificateStatus), default=CertificateStatus.queued, nullable=False, index=True)
    blockchain_tx: Mapped[str | None] = mapped_column(String(128), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
