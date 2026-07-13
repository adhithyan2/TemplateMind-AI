import os
import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.document import Document
from app.models.block import DocumentBlock
from app.models.ai_history import AIHistory, AIActionType
from app.schemas.ai import (
    AIActionRequest,
    AIActionResponse,
    AIGenerateSectionRequest,
    AISuggestImprovementsRequest,
    AISuggestImprovementsResponse,
    AIAutoFillRequest,
    AIAutoFillResponse,
    AISuggestion,
    ResumeAnalyzerRequest,
    ResumeAnalyzerResponse,
    ATSScoreRequest,
    ATSScoreResponse,
    GrammarAnalysisRequest,
    GrammarAnalysisResponse,
    KeywordAnalysisRequest,
    KeywordAnalysisResponse,
    JobMatchRequest,
    JobMatchResponse,
    CoverLetterRequest,
    CoverLetterResponse,
    StudyPlannerRequest,
    StudyPlannerResponse,
    AttendanceAnalyticsRequest,
    AttendanceAnalyticsResponse,
    ExpenseAnalyzerRequest,
    ExpenseAnalyzerResponse,
    InterviewEvaluatorRequest,
    InterviewEvaluatorResponse,
    PlacementAssistantRequest,
    PlacementAssistantResponse,
    TranslatePDFRequest,
    TranslatePDFResponse,
    OCRExtractRequest,
    OCRExtractResponse,
)
from app.ai_service.gemini_service import GeminiService

router = APIRouter()


@router.post("/action", response_model=AIActionResponse)
async def ai_action(
    data: AIActionRequest,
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
        select(DocumentBlock).where(DocumentBlock.id == data.block_id)
    )
    block = block_result.scalar_one_or_none()
    if not block:
        raise HTTPException(status_code=404, detail="Block not found")
    service = GeminiService()
    start = time.time()
    result = await service.process_content(
        content=block.content,
        action_type=data.action_type,
        tone=data.tone,
        custom_prompt=data.custom_prompt,
        style=block.style,
    )
    elapsed = int((time.time() - start) * 1000)
    history = AIHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        block_id=data.block_id,
        action_type=data.action_type,
        original_content=block.content,
        modified_content=result,
        prompt_used=data.custom_prompt,
        processing_time_ms=elapsed,
    )
    db.add(history)
    block.content = result
    await db.flush()
    return AIActionResponse(
        block_id=data.block_id,
        original_content=block.content,
        modified_content=result,
        action_type=data.action_type,
        processing_time_ms=elapsed,
    )


@router.post("/generate-section", response_model=dict)
async def generate_section(
    data: AIGenerateSectionRequest,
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
    service = GeminiService()
    generated_content = await service.generate_section(
        section_title=data.section_title,
        context=data.context,
        style=data.style,
    )
    return {"content": generated_content, "section_title": data.section_title}


@router.post("/suggest-improvements", response_model=AISuggestImprovementsResponse)
async def suggest_improvements(
    data: AISuggestImprovementsRequest,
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
    block_query = select(DocumentBlock).where(
        DocumentBlock.document_id == data.document_id
    )
    if data.block_ids:
        block_query = block_query.where(DocumentBlock.id.in_(data.block_ids))
    block_result = await db.execute(block_query)
    blocks = block_result.scalars().all()
    service = GeminiService()
    suggestions = await service.suggest_improvements(blocks)
    return AISuggestImprovementsResponse(suggestions=suggestions)


@router.post("/auto-fill", response_model=AIAutoFillResponse)
async def auto_fill(
    data: AIAutoFillRequest,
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
        select(DocumentBlock).where(
            DocumentBlock.document_id == data.document_id,
            DocumentBlock.block_type == "placeholder",
        )
    )
    placeholders = block_result.scalars().all()
    if not placeholders:
        return AIAutoFillResponse(filled_fields=[], message="No placeholders found")
    service = GeminiService()
    filled = await service.auto_fill_fields(placeholders, document.doc_metadata)
    for ph, new_content in zip(placeholders, filled):
        ph.content = new_content
    await db.flush()
    return AIAutoFillResponse(
        filled_fields=[{"block_id": p.id, "field": p.content.get("label", "")} for p in placeholders],
        message=f"Filled {len(filled)} placeholder fields",
    )


@router.post("/resume-analyzer", response_model=ResumeAnalyzerResponse)
async def resume_analyzer(
    data: ResumeAnalyzerRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    resume_text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    result = await service.resume_analyzer(resume_text)
    start = time.time()
    history = AIHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        action_type="resume_analyzer",
        original_content={"text": resume_text[:500]},
        modified_content=result,
        processing_time_ms=int((time.time() - start) * 1000),
    )
    db.add(history)
    await db.flush()
    return ResumeAnalyzerResponse(**result)


@router.post("/ats-score", response_model=ATSScoreResponse)
async def ats_score(
    data: ATSScoreRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    resume_text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    result = await service.ats_score(resume_text, data.job_description)
    history = AIHistory(
        user_id=current_user.id,
        document_id=data.document_id,
        action_type="ats_score",
        original_content={"text": resume_text[:500]},
        modified_content=result,
        processing_time_ms=0,
    )
    db.add(history)
    await db.flush()
    return ATSScoreResponse(**result)


@router.post("/grammar-analysis", response_model=GrammarAnalysisResponse)
async def grammar_analysis(
    data: GrammarAnalysisRequest,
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
    if data.block_id:
        block_result = await db.execute(
            select(DocumentBlock).where(DocumentBlock.id == data.block_id)
        )
        block = block_result.scalar_one_or_none()
        text = (block.content or {}).get("text", "") if block else ""
    else:
        block_result = await db.execute(
            select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
        )
        blocks = block_result.scalars().all()
        text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    result = await service.grammar_analysis(text)
    return GrammarAnalysisResponse(**result)


@router.post("/keyword-analysis", response_model=KeywordAnalysisResponse)
async def keyword_analysis(
    data: KeywordAnalysisRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    result = await service.keyword_analysis(text)
    return KeywordAnalysisResponse(**result)


@router.post("/job-match", response_model=JobMatchResponse)
async def job_match(
    data: JobMatchRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    resume_text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    result = await service.job_match(resume_text, data.job_description)
    return JobMatchResponse(**result)


@router.post("/cover-letter", response_model=CoverLetterResponse)
async def cover_letter(
    data: CoverLetterRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    resume_text = "\n".join((b.content or {}).get("text", "") for b in blocks)
    service = GeminiService()
    cover = await service.generate_cover_letter(resume_text, data.job_title, data.company, data.job_description)
    return CoverLetterResponse(cover_letter=cover)


@router.post("/study-planner", response_model=StudyPlannerResponse)
async def study_planner(
    data: StudyPlannerRequest,
    current_user: User = Depends(get_current_user),
):
    service = GeminiService()
    result = await service.study_planner(data.subject, data.duration_weeks, data.topics, data.hours_per_week)
    return StudyPlannerResponse(**result)


@router.post("/attendance-analytics", response_model=AttendanceAnalyticsResponse)
async def attendance_analytics(
    data: AttendanceAnalyticsRequest,
    current_user: User = Depends(get_current_user),
):
    service = GeminiService()
    result = await service.attendance_analytics(data.attendance_data)
    return AttendanceAnalyticsResponse(**result)


@router.post("/expense-analyzer", response_model=ExpenseAnalyzerResponse)
async def expense_analyzer(
    data: ExpenseAnalyzerRequest,
    current_user: User = Depends(get_current_user),
):
    service = GeminiService()
    result = await service.expense_analyzer(data.expense_data)
    return ExpenseAnalyzerResponse(**result)


@router.post("/interview-evaluator", response_model=InterviewEvaluatorResponse)
async def interview_evaluator(
    data: InterviewEvaluatorRequest,
    current_user: User = Depends(get_current_user),
):
    service = GeminiService()
    result = await service.interview_evaluator(data.interview_notes, data.job_requirements)
    return InterviewEvaluatorResponse(**result)


@router.post("/placement-assistant", response_model=PlacementAssistantResponse)
async def placement_assistant(
    data: PlacementAssistantRequest,
    current_user: User = Depends(get_current_user),
):
    service = GeminiService()
    result = await service.placement_assistant(data.student_profile, data.preferences)
    return PlacementAssistantResponse(**result)


@router.post("/translate", response_model=TranslatePDFResponse)
async def translate_pdf(
    data: TranslatePDFRequest,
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
        select(DocumentBlock).where(DocumentBlock.document_id == data.document_id)
    )
    blocks = block_result.scalars().all()
    service = GeminiService()
    translated_blocks = []
    for block in blocks:
        text = (block.content or {}).get("text", "")
        if text:
            translated = await service.translate_pdf(text, data.target_language)
            block.content["text"] = translated
            translated_blocks.append({"block_id": block.id, "text": translated})
    await db.flush()
    return TranslatePDFResponse(translated_content={"blocks": translated_blocks}, target_language=data.target_language)


@router.post("/image-ocr", response_model=OCRExtractResponse)
async def image_ocr(
    data: OCRExtractRequest,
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
        select(DocumentBlock).where(DocumentBlock.id == data.block_id)
    )
    block = block_result.scalar_one_or_none()
    if not block:
        raise HTTPException(status_code=404, detail="Block not found")
    if block.block_type != "image":
        raise HTTPException(status_code=400, detail="Block is not an image")
    image_path = (block.content or {}).get("image_path", "")
    if not image_path or not os.path.exists(image_path):
        raise HTTPException(status_code=404, detail="Image file not found")
    service = GeminiService()
    result = await service.extract_image_text(image_path)
    extracted_text = result.get("text", "")
    block.content["ocr_text"] = extracted_text
    await db.flush()
    return OCRExtractResponse(
        block_id=data.block_id,
        extracted_text=extracted_text,
        has_table=result.get("has_table", False),
        structured_data=result.get("structured_data"),
        image_path=image_path,
    )
