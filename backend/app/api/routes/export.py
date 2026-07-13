import os
import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.core.config import settings
from app.models.user import User
from app.models.document import Document
from app.models.block import DocumentBlock
from app.models.export_history import ExportHistory, ExportFormat
from app.schemas.export import ExportRequest, ExportResponse, ExportHistoryResponse
from app.pdf_engine.pdf_renderer import PDFRenderer

router = APIRouter()


@router.post("/pdf", response_model=ExportResponse)
async def export_pdf(
    data: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == data.document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    output_filename = f"{uuid.uuid4()}_{document.original_filename}"
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    renderer = PDFRenderer()
    result = await renderer.render(document.id, output_path, db)
    export_record = ExportHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        export_format=ExportFormat.PDF,
        file_path=output_path,
        file_size=result.get("file_size", 0),
    )
    db.add(export_record)
    await db.flush()
    await db.refresh(export_record)
    return ExportResponse.model_validate(export_record)


@router.post("/docx", response_model=ExportResponse)
async def export_docx(
    data: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == data.document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    block_result = await db.execute(
        select(DocumentBlock)
        .where(DocumentBlock.document_id == data.document_id)
        .order_by(DocumentBlock.reading_order)
    )
    blocks = block_result.scalars().all()

    from docx import Document as DocxDocument
    from docx.shared import Pt, Inches, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    docx_doc = DocxDocument()
    align_map = {"left": WD_ALIGN_PARAGRAPH.LEFT, "center": WD_ALIGN_PARAGRAPH.CENTER,
                 "right": WD_ALIGN_PARAGRAPH.RIGHT, "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}

    for block in blocks:
        content = block.content or {}
        style = block.style or {}
        text = content.get("text", "")
        if not text:
            continue
        para = docx_doc.add_paragraph()
        run = para.add_run(text)
        font_size = style.get("font_size", 12)
        run.font.size = Pt(font_size)
        if style.get("bold"):
            run.bold = True
        if style.get("italic"):
            run.italic = True
        font_color = style.get("font_color", "#000000")
        if font_color.startswith("#"):
            try:
                hex_val = font_color.lstrip("#")
                from docx.shared import RGBColor
                run.font.color.rgb = RGBColor(
                    int(hex_val[0:2], 16),
                    int(hex_val[2:4], 16),
                    int(hex_val[4:6], 16),
                )
            except (ValueError, IndexError):
                pass
        alignment = style.get("alignment", "left")
        para.alignment = align_map.get(alignment, WD_ALIGN_PARAGRAPH.LEFT)

    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    output_filename = f"{uuid.uuid4()}_{os.path.splitext(document.original_filename)[0]}.docx"
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    docx_doc.save(output_path)
    file_size = os.path.getsize(output_path)

    export_record = ExportHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        export_format=ExportFormat.DOCX,
        file_path=output_path,
        file_size=file_size,
    )
    db.add(export_record)
    await db.flush()
    await db.refresh(export_record)
    return ExportResponse.model_validate(export_record)


@router.post("/pptx", response_model=ExportResponse)
async def export_pptx(
    data: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == data.document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    block_result = await db.execute(
        select(DocumentBlock)
        .where(DocumentBlock.document_id == data.document_id)
        .order_by(DocumentBlock.reading_order)
    )
    blocks = block_result.scalars().all()

    from pptx import Presentation
    from pptx.util import Pt, Inches
    from pptx.dml.color import RGBColor

    prs = Presentation()
    slide_layout = prs.slide_layouts[1]
    slide = prs.slides.add_slide(slide_layout)

    for block in blocks:
        content = block.content or {}
        style = block.style or {}
        text = content.get("text", "")
        if not text:
            continue
        txBox = slide.shapes.add_textbox(
            Inches(0.5), Inches(len(list(slide.shapes)) * 0.5 + 0.5),
            Inches(8), Inches(0.5)
        )
        tf = txBox.text_frame
        tf.text = text
        for para in tf.paragraphs:
            for run in para.runs:
                run.font.size = Pt(style.get("font_size", 12))

    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    output_filename = f"{uuid.uuid4()}_{os.path.splitext(document.original_filename)[0]}.pptx"
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
    prs.save(output_path)
    file_size = os.path.getsize(output_path)

    export_record = ExportHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        export_format=ExportFormat.PPTX,
        file_path=output_path,
        file_size=file_size,
    )
    db.add(export_record)
    await db.flush()
    await db.refresh(export_record)
    return ExportResponse.model_validate(export_record)


@router.post("/image", response_model=ExportResponse)
async def export_image(
    data: ExportRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc_result = await db.execute(
        select(Document).where(
            Document.id == data.document_id,
            Document.user_id == current_user.id,
        )
    )
    document = doc_result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    img_format = (data.options or {}).get("format", "png").lower()
    if img_format not in ("png", "jpeg", "jpg"):
        img_format = "png"

    from app.pdf_engine.pdf_renderer import PDFRenderer
    os.makedirs(settings.OUTPUT_DIR, exist_ok=True)
    pdf_path = os.path.join(settings.OUTPUT_DIR, f"{uuid.uuid4()}_temp.pdf")
    renderer = PDFRenderer()
    await renderer.render(document.id, pdf_path, db)

    import fitz
    doc_pdf = fitz.open(pdf_path)
    ext = "jpeg" if img_format in ("jpeg", "jpg") else "png"
    fmt = "jpeg" if img_format in ("jpeg", "jpg") else "png"
    output_filename = f"{uuid.uuid4()}_{os.path.splitext(document.original_filename)[0]}.{ext}"
    output_path = os.path.join(settings.OUTPUT_DIR, output_filename)

    if doc_pdf.page_count > 0:
        page = doc_pdf[0]
        pix = page.get_pixmap(dpi=200)
        pix.save(output_path)
    doc_pdf.close()
    os.remove(pdf_path)
    file_size = os.path.getsize(output_path)

    export_record = ExportHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        export_format=ExportFormat.PNG if ext == "png" else ExportFormat.JPEG,
        file_path=output_path,
        file_size=file_size,
    )
    db.add(export_record)
    await db.flush()
    await db.refresh(export_record)
    return ExportResponse.model_validate(export_record)


@router.get("/download/{export_id}")
async def download_export(
    export_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ExportHistory).where(
            ExportHistory.id == export_id,
            ExportHistory.user_id == current_user.id,
        )
    )
    export_record = result.scalar_one_or_none()
    if not export_record:
        raise HTTPException(status_code=404, detail="Export not found")
    if not os.path.exists(export_record.file_path):
        raise HTTPException(status_code=404, detail="File not found")

    media_types = {
        "pdf": "application/pdf",
        "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
        "png": "image/png",
        "jpeg": "image/jpeg",
    }
    mime = media_types.get(export_record.export_format, "application/octet-stream")
    return FileResponse(
        export_record.file_path,
        media_type=mime,
        filename=os.path.basename(export_record.file_path),
    )


@router.get("/history", response_model=ExportHistoryResponse)
async def get_export_history(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(ExportHistory)
        .where(ExportHistory.user_id == current_user.id)
        .order_by(desc(ExportHistory.created_at))
    )
    exports = result.scalars().all()
    return ExportHistoryResponse(
        items=[ExportResponse.model_validate(e) for e in exports],
        total=len(exports),
    )
