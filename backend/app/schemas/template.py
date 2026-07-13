from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from datetime import datetime


class TemplateResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    category: str
    thumbnail_url: Optional[str] = None
    page_count: int
    is_public: bool
    usage_count: int
    tmpl_metadata: dict = Field(validation_alias="tmpl_metadata", serialization_alias="metadata")
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)


class TemplateListResponse(BaseModel):
    items: list[TemplateResponse]
    total: int
    page: int
    page_size: int
