import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime, Text, ForeignKey, Enum as SAEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, GUID
import enum


class DocumentStatus(str, enum.Enum):
    UPLOADING = "uploading"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"


class DocumentType(str, enum.Enum):
    INTERNSHIP_REPORT = "internship_report"
    ASSIGNMENT = "assignment"
    CERTIFICATE = "certificate"
    OFFER_LETTER = "offer_letter"
    INVOICE = "invoice"
    RESUME = "resume"
    BUSINESS_PROPOSAL = "business_proposal"
    PROJECT_REPORT = "project_report"
    MEETING_MINUTES = "meeting_minutes"
    STUDY_NOTES = "study_notes"
    OTHER = "other"


class Document(Base):
    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(
        GUID, primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("users.id"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    original_filename: Mapped[str] = mapped_column(String(500), nullable=False)
    original_file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    processed_file_path: Mapped[str] = mapped_column(String(1000), nullable=True)
    thumbnail_url: Mapped[str] = mapped_column(String(1000), nullable=True)
    page_count: Mapped[int] = mapped_column(Integer, default=0)
    file_size: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[DocumentStatus] = mapped_column(
        SAEnum(DocumentStatus), default=DocumentStatus.UPLOADING
    )
    document_type: Mapped[DocumentType] = mapped_column(
        SAEnum(DocumentType), default=DocumentType.OTHER
    )
    doc_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="documents")
    blocks = relationship("DocumentBlock", back_populates="document", cascade="all, delete-orphan")
    projects = relationship("Project", back_populates="document", cascade="all, delete-orphan")
    ai_history = relationship("AIHistory", back_populates="document", cascade="all, delete-orphan")
    export_history = relationship("ExportHistory", back_populates="document", cascade="all, delete-orphan")
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan")
