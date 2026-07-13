import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, Text, ForeignKey, Enum as SAEnum, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.core.database import Base, GUID
import enum


class AIActionType(str, enum.Enum):
    REWRITE = "rewrite"
    GRAMMAR_CORRECT = "grammar_correct"
    SIMPLIFY = "simplify"
    EXPAND = "expand"
    SHORTEN = "shorten"
    SUMMARIZE = "summarize"
    TONE_CHANGE = "tone_change"
    GENERATE_SECTION = "generate_section"
    AUTO_FILL = "auto_fill"
    FORMAT_SUGGEST = "format_suggest"
    IMPROVE_WRITING = "improve_writing"
    RESUME_ANALYZER = "resume_analyzer"
    ATS_SCORE = "ats_score"
    GRAMMAR_ANALYSIS = "grammar_analysis"
    KEYWORD_ANALYSIS = "keyword_analysis"
    JOB_MATCH = "job_match"
    COVER_LETTER = "cover_letter"
    STUDY_PLANNER = "study_planner"
    ATTENDANCE_ANALYTICS = "attendance_analytics"
    EXPENSE_ANALYZER = "expense_analyzer"
    INTERVIEW_EVALUATOR = "interview_evaluator"
    PLACEMENT_ASSISTANT = "placement_assistant"
    DOCUMENT_SUMMARIZER = "document_summarizer"
    PDF_TRANSLATOR = "pdf_translator"
    DOCUMENT_REWRITER = "document_rewriter"


class AIHistory(Base):
    __tablename__ = "ai_history"

    id: Mapped[str] = mapped_column(
        GUID, primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )
    user_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("users.id"), nullable=False, index=True
    )
    document_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("documents.id"), nullable=False
    )
    block_id: Mapped[str] = mapped_column(
        GUID, ForeignKey("document_blocks.id"), nullable=True
    )
    action_type: Mapped[AIActionType] = mapped_column(SAEnum(AIActionType), nullable=False)
    original_content: Mapped[dict] = mapped_column(JSON, default=dict)
    modified_content: Mapped[dict] = mapped_column(JSON, default=dict)
    prompt_used: Mapped[str] = mapped_column(Text, nullable=True)
    ai_model: Mapped[str] = mapped_column(String(100), default="gemini-pro")
    processing_time_ms: Mapped[int] = mapped_column(default=0)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
    )

    user = relationship("User", back_populates="ai_history")
    document = relationship("Document", back_populates="ai_history")
