import os
import uuid
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.document import Document, DocumentStatus, DocumentType
from app.models.ai_history import AIHistory
from app.models.export_history import ExportHistory
from app.models.block import DocumentBlock
from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    DocumentUpdate,
    DocumentUploadResponse,
    DashboardStats,
)
from app.services.document_processor import DocumentProcessor

router = APIRouter()


@router.post("/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    title: str = Form(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are supported",
        )
    if file.size > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="File too large. Maximum size is 10MB",
        )
    file_id = str(uuid.uuid4())
    safe_filename = f"{file_id}_{file.filename}"
    upload_path = os.path.join(settings.UPLOAD_DIR, safe_filename)

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    content = await file.read()
    with open(upload_path, "wb") as f:
        f.write(content)

    doc_title = title or os.path.splitext(file.filename)[0]
    document = Document(
        user_id=current_user.id,
        title=doc_title,
        original_filename=file.filename,
        original_file_path=upload_path,
        file_size=len(content),
        status=DocumentStatus.PROCESSING,
    )
    db.add(document)
    await db.flush()
    await db.refresh(document)

    try:
        processor = DocumentProcessor()
        result = await processor.process(document.id, upload_path, db)
        document.status = DocumentStatus.READY
        document.page_count = result.get("page_count", 0)
        document.doc_metadata = result.get("metadata", {})
        document.document_type = result.get("document_type", DocumentType.OTHER)
        await db.flush()
    except Exception as e:
        document.status = DocumentStatus.ERROR
        document.doc_metadata = {"error": str(e)}
        await db.flush()

    return DocumentUploadResponse(
        id=document.id,
        title=document.title,
        original_filename=document.original_filename,
        file_size=document.file_size,
        status=document.status.value,
        created_at=document.created_at,
    )


@router.get("", response_model=DocumentListResponse)
async def list_documents(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Document).where(Document.user_id == current_user.id)
    if status:
        query = query.where(Document.status == status)
    query = query.order_by(desc(Document.updated_at))

    total_result = await db.execute(
        select(func.count()).select_from(query.subquery())
    )
    total = total_result.scalar()

    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)
    result = await db.execute(query)
    documents = result.scalars().all()

    return DocumentListResponse(
        items=[DocumentResponse.model_validate(d) for d in documents],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_count = await db.execute(
        select(func.count()).where(
            Document.user_id == current_user.id
        ).select_from(Document)
    )
    total_docs = doc_count.scalar() or 0

    ai_count = await db.execute(
        select(func.count()).where(
            AIHistory.user_id == current_user.id
        ).select_from(AIHistory)
    )
    total_ai = ai_count.scalar() or 0

    export_count = await db.execute(
        select(func.count()).where(
            ExportHistory.user_id == current_user.id
        ).select_from(ExportHistory)
    )
    total_exports = export_count.scalar() or 0

    block_count = await db.execute(
        select(func.count()).select_from(DocumentBlock)
        .where(DocumentBlock.document_id.in_(
            select(Document.id).where(Document.user_id == current_user.id)
        ))
    )
    total_blocks = block_count.scalar() or 0

    return DashboardStats(
        total_documents=total_docs,
        ai_actions=total_ai,
        exports=total_exports,
        total_blocks=total_blocks,
    )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return DocumentResponse.model_validate(document)


@router.patch("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: str,
    data: DocumentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if data.title is not None:
        document.title = data.title
    if data.document_type is not None:
        document.document_type = data.document_type
    await db.flush()
    await db.refresh(document)
    return DocumentResponse.model_validate(document)


@router.delete("/{document_id}", status_code=204)
async def delete_document(
    document_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.user_id == current_user.id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    if os.path.exists(document.original_file_path):
        os.remove(document.original_file_path)
    await db.delete(document)
