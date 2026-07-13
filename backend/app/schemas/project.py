from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ProjectCreate(BaseModel):
    document_id: str
    title: str


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    status: Optional[str] = None
    content_snapshot: Optional[dict] = None


class ProjectResponse(BaseModel):
    id: str
    user_id: str
    document_id: str
    title: str
    status: str
    content_snapshot: dict
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class ProjectListResponse(BaseModel):
    items: list[ProjectResponse]
    total: int
