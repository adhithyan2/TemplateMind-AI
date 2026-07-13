from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.document import Document
from app.models.block import DocumentBlock
from app.models.version import DocumentVersion
from app.schemas.version import DocumentVersionResponse, DocumentVersionListResponse, CreateVersionRequest

router = APIRouter()


@router.get("/{document_id}/versions", response_model=DocumentVersionListResponse)
async def list_versions(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    if not doc.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Document not found")

    result = await db.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(desc(DocumentVersion.version_number))
    )
    versions = result.scalars().all()
    return DocumentVersionListResponse(
        items=[DocumentVersionResponse.model_validate(v) for v in versions],
        total=len(versions),
    )


@router.post("/{document_id}/versions", response_model=DocumentVersionResponse)
async def create_version(
    document_id: str,
    data: CreateVersionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    last_ver = await db.execute(
        select(func.max(DocumentVersion.version_number))
        .where(DocumentVersion.document_id == document_id)
    )
    max_num = last_ver.scalar() or 0

    blocks = await db.execute(
        select(DocumentBlock)
        .where(DocumentBlock.document_id == document_id)
        .order_by(DocumentBlock.reading_order)
    )
    blocks_data = []
    for b in blocks.scalars().all():
        blocks_data.append({
            "id": b.id,
            "block_type": b.block_type.value if hasattr(b.block_type, "value") else b.block_type,
            "content": b.content,
            "style": b.style,
            "position": b.position,
            "reading_order": b.reading_order,
            "is_locked": b.is_locked,
        })

    version = DocumentVersion(
        document_id=document_id,
        version_number=max_num + 1,
        blocks_snapshot={"blocks": blocks_data},
        title_snapshot=document.title,
        change_description=data.change_description,
    )
    db.add(version)
    await db.flush()
    await db.refresh(version)
    return DocumentVersionResponse.model_validate(version)


@router.get("/{document_id}/versions/{version_id}", response_model=DocumentVersionResponse)
async def get_version(
    document_id: str,
    version_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    if not doc.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Document not found")

    result = await db.execute(
        select(DocumentVersion).where(
            DocumentVersion.id == version_id,
            DocumentVersion.document_id == document_id,
        )
    )
    version = result.scalar_one_or_none()
    if not version:
        raise HTTPException(status_code=404, detail="Version not found")
    return DocumentVersionResponse.model_validate(version)
