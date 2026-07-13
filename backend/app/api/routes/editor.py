import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.document import Document, DocumentStatus
from app.models.block import DocumentBlock, BlockType
from app.schemas.block import BlockResponse, BlockUpdate, BlockCreate
from app.pdf_engine.layout_engine import LayoutEngine

router = APIRouter()


@router.get("/{document_id}/blocks", response_model=list[BlockResponse])
async def get_document_blocks(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    result = await db.execute(
        select(DocumentBlock)
        .where(DocumentBlock.document_id == document_id)
        .order_by(DocumentBlock.reading_order)
    )
    blocks = result.scalars().all()
    return [BlockResponse.model_validate(b) for b in blocks]


@router.patch("/blocks/{block_id}", response_model=BlockResponse)
async def update_block(
    block_id: str,
    data: BlockUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(DocumentBlock)
        .join(Document)
        .where(
            DocumentBlock.id == block_id,
            Document.user_id == current_user.id,
        )
    )
    block = result.scalar_one_or_none()
    if not block:
        raise HTTPException(status_code=404, detail="Block not found")
    if data.content is not None:
        block.content = data.content
    if data.style is not None:
        current_style = dict(block.style) if block.style else {}
        current_style.update(data.style.model_dump(exclude_none=True))
        block.style = current_style
    if data.is_locked is not None:
        block.is_locked = data.is_locked
    await db.flush()
    await db.refresh(block)

    engine = LayoutEngine()
    await engine.adjust_layout(block, db)

    return BlockResponse.model_validate(block)


@router.post("/{document_id}/blocks", response_model=BlockResponse, status_code=201)
async def create_block(
    document_id: str,
    data: BlockCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    block = DocumentBlock(
        document_id=document_id,
        block_type=data.block_type,
        content=data.content,
        style=data.style.model_dump() if data.style else {},
        position=data.position.model_dump() if data.position else {},
        reading_order=data.reading_order,
        parent_id=data.parent_id,
    )
    db.add(block)
    await db.flush()
    await db.refresh(block)
    return BlockResponse.model_validate(block)


@router.delete("/blocks/{block_id}", status_code=204)
async def delete_block(
    block_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(DocumentBlock)
        .join(Document)
        .where(
            DocumentBlock.id == block_id,
            Document.user_id == current_user.id,
        )
    )
    block = result.scalar_one_or_none()
    if not block:
        raise HTTPException(status_code=404, detail="Block not found")
    await db.delete(block)


@router.post("/{document_id}/images", response_model=BlockResponse, status_code=201)
async def upload_image(
    document_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    ext = os.path.splitext(file.filename or "image.png")[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".gif", ".webp"):
        raise HTTPException(status_code=400, detail="Unsupported image format")
    images_dir = os.path.join(settings.UPLOAD_DIR, "images", document_id)
    os.makedirs(images_dir, exist_ok=True)
    filename = f"upload_{uuid.uuid4().hex[:12]}{ext}"
    filepath = os.path.join(images_dir, filename)
    content = await file.read()
    with open(filepath, "wb") as f:
        f.write(content)
    block = DocumentBlock(
        document_id=document_id,
        block_type=BlockType.IMAGE,
        content={
            "image_path": filepath.replace("\\", "/"),
            "image_ext": ext.lstrip("."),
            "width": 0,
            "height": 0,
            "alt_text": file.filename or "",
            "ocr_text": "",
        },
        position={
            "x": 50,
            "y": 100,
            "width": 500,
            "height": 300,
            "page_number": 1,
            "rotation": 0,
        },
    )
    db.add(block)
    await db.flush()
    await db.refresh(block)
    return BlockResponse.model_validate(block)
