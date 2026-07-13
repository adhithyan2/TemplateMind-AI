from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime


class BlockStyle(BaseModel):
    font_family: Optional[str] = None
    font_size: Optional[float] = None
    font_color: Optional[str] = None
    bold: Optional[bool] = None
    italic: Optional[bool] = None
    underline: Optional[bool] = None
    alignment: Optional[str] = None
    line_spacing: Optional[float] = None
    paragraph_spacing: Optional[float] = None
    indentation: Optional[float] = None
    background_color: Optional[str] = None
    border_color: Optional[str] = None
    border_width: Optional[float] = None
    text_transform: Optional[str] = None


class BlockPosition(BaseModel):
    x: float
    y: float
    width: float
    height: float
    page_number: int
    rotation: Optional[float] = 0


class BlockResponse(BaseModel):
    id: str
    document_id: str
    parent_id: Optional[str] = None
    block_type: str
    content: dict
    style: BlockStyle
    position: BlockPosition
    reading_order: int
    confidence: float
    is_locked: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BlockUpdate(BaseModel):
    content: Optional[dict] = None
    style: Optional[BlockStyle] = None
    is_locked: Optional[bool] = None


class BlockCreate(BaseModel):
    block_type: str
    content: dict
    style: Optional[BlockStyle] = None
    position: BlockPosition
    reading_order: int
    parent_id: Optional[str] = None
