import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Text, Integer, ForeignKey, Enum as SAEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base, GUID
import enum


class TemplateCategory(str, enum.Enum):
    INTERNSHIP = "internship"
    ASSIGNMENT = "assignment"
    CERTIFICATE = "certificate"
    OFFER_LETTER = "offer_letter"
    INVOICE = "invoice"
    RESUME = "resume"
    PROPOSAL = "proposal"
    REPORT = "report"
    LETTER = "letter"
    FORM = "form"
    OTHER = "other"


class Template(Base):
    __tablename__ = "templates"

    id: Mapped[str] = mapped_column(
        GUID, primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("users.id"), nullable=True
    )
    name: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    category: Mapped[TemplateCategory] = mapped_column(
        SAEnum(TemplateCategory), default=TemplateCategory.OTHER
    )
    file_path: Mapped[str] = mapped_column(String(1000), nullable=False)
    thumbnail_url: Mapped[str] = mapped_column(String(1000), nullable=True)
    page_count: Mapped[int] = mapped_column(Integer, default=1)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False)
    usage_count: Mapped[int] = mapped_column(Integer, default=0)
    tmpl_metadata: Mapped[dict] = mapped_column("metadata", JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )
