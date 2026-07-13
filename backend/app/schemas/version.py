from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class DocumentVersionResponse(BaseModel):
    id: str
    document_id: str
    version_number: int
    change_description: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class DocumentVersionListResponse(BaseModel):
    items: list[DocumentVersionResponse]
    total: int


class CreateVersionRequest(BaseModel):
    change_description: Optional[str] = None
