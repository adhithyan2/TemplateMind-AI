from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class ExportRequest(BaseModel):
    document_id: str
    export_format: str = "pdf"
    options: Optional[dict] = None


class ExportResponse(BaseModel):
    id: str
    document_id: str
    export_format: str
    file_path: str
    file_size: int
    created_at: datetime

    model_config = {"from_attributes": True}


class ExportHistoryResponse(BaseModel):
    items: list[ExportResponse]
    total: int
