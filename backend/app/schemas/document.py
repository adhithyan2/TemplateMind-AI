from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Any
from datetime import datetime


class DashboardStats(BaseModel):
    total_documents: int
    ai_actions: int
    exports: int
    total_blocks: int


class DocumentUploadResponse(BaseModel):
    id: str
    title: str
    original_filename: str
    file_size: int
    status: str
    created_at: datetime


class DocumentResponse(BaseModel):
    id: str
    user_id: str
    title: str
    original_filename: str
    thumbnail_url: Optional[str] = None
    page_count: int
    file_size: int
    status: str
    document_type: str
    doc_metadata: dict = Field(validation_alias="doc_metadata", serialization_alias="metadata")
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class DocumentListResponse(BaseModel):
    items: list[DocumentResponse]
    total: int
    page: int
    page_size: int


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    document_type: Optional[str] = None
