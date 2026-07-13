import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, DateTime, ForeignKey, Enum as SAEnum, Float, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, GUID
import enum


class BlockType(str, enum.Enum):
    TITLE = "title"
    SUBTITLE = "subtitle"
    HEADING = "heading"
    PARAGRAPH = "paragraph"
    TEXT = "text"
    LIST_ITEM = "list_item"
    BULLET_LIST = "bullet_list"
    NUMBERED_LIST = "numbered_list"
    TABLE = "table"
    IMAGE = "image"
    HEADER = "header"
    FOOTER = "footer"
    LOGO = "logo"
    SIGNATURE = "signature"
    PAGE_NUMBER = "page_number"
    QR_CODE = "qr_code"
    STAMP = "stamp"
    PLACEHOLDER = "placeholder"
    SEPARATOR = "separator"


class DocumentBlock(Base):
    __tablename__ = "document_blocks"

    id: Mapped[str] = mapped_column(
        GUID, primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    document_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("documents.id"), nullable=False, index=True
    )
    parent_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("document_blocks.id"), nullable=True
    )
    block_type: Mapped[BlockType] = mapped_column(SAEnum(BlockType), nullable=False)
    content: Mapped[dict] = mapped_column(JSON, default=dict)
    style: Mapped[dict] = mapped_column(JSON, default=dict)
    position: Mapped[dict] = mapped_column(JSON, default=dict)
    reading_order: Mapped[int] = mapped_column(Integer, default=0)
    confidence: Mapped[float] = mapped_column(Float, default=1.0)
    is_locked: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    document = relationship("Document", back_populates="blocks")
    children = relationship("DocumentBlock", cascade="all, delete-orphan", remote_side=[id], single_parent=True)
