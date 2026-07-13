from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime


class AIActionRequest(BaseModel):
    document_id: str
    block_id: str
    action_type: str = Field(..., description="rewrite, grammar_correct, simplify, expand, shorten, summarize, tone_change")
    custom_prompt: Optional[str] = None
    tone: Optional[str] = Field(None, description="formal, academic, business, technical, friendly")
    target_language: Optional[str] = None


class AIActionResponse(BaseModel):
    block_id: str
    original_content: dict
    modified_content: dict
    action_type: str
    processing_time_ms: int


class AIGenerateSectionRequest(BaseModel):
    document_id: str
    section_title: str
    context: Optional[str] = None
    style: Optional[dict] = None


class AISuggestImprovementsRequest(BaseModel):
    document_id: str
    block_ids: Optional[list[str]] = None


class AISuggestion(BaseModel):
    block_id: str
    suggestion_type: str
    message: str
    severity: str
    original: Optional[str] = None
    suggestion: Optional[str] = None


class AISuggestImprovementsResponse(BaseModel):
    suggestions: list[AISuggestion]


class AIAutoFillRequest(BaseModel):
    document_id: str


class AIAutoFillResponse(BaseModel):
    filled_fields: list[dict]
    message: str


class ResumeAnalyzerRequest(BaseModel):
    document_id: str


class ResumeAnalyzerResponse(BaseModel):
    overall_score: int
    summary: str
    strengths: list[str]
    weaknesses: list[str]
    missing_keywords: list[str]
    suggestions: list[str]


class ATSScoreRequest(BaseModel):
    document_id: str
    job_description: str


class ATSScoreResponse(BaseModel):
    ats_score: int
    keyword_match: float
    missing_skills: list[str]
    matched_skills: list[str]
    format_score: int
    recommendations: list[str]


class GrammarAnalysisRequest(BaseModel):
    document_id: str
    block_id: Optional[str] = None


class GrammarAnalysisResponse(BaseModel):
    error_count: int
    readability_score: int
    issues: list[dict]
    overall_assessment: str


class KeywordAnalysisRequest(BaseModel):
    document_id: str


class KeywordAnalysisResponse(BaseModel):
    keywords: list[dict]
    industry_tags: list[str]
    suggested_keywords: list[str]


class JobMatchRequest(BaseModel):
    document_id: str
    job_description: str


class JobMatchResponse(BaseModel):
    match_percentage: int
    matched_qualifications: list[str]
    missing_qualifications: list[str]
    experience_match: int
    education_match: int
    skills_match: int
    detailed_feedback: str


class CoverLetterRequest(BaseModel):
    document_id: str
    job_title: str
    company: str
    job_description: str


class CoverLetterResponse(BaseModel):
    cover_letter: str


class StudyPlannerRequest(BaseModel):
    subject: str
    duration_weeks: int
    topics: str
    hours_per_week: int


class StudyPlannerResponse(BaseModel):
    weekly_plan: list[dict]
    recommended_resources: list[str]
    tips: list[str]


class AttendanceAnalyticsRequest(BaseModel):
    attendance_data: str


class AttendanceAnalyticsResponse(BaseModel):
    overall_percentage: float
    total_classes: int
    attended: int
    missed: int
    monthly_breakdown: list[dict]
    status: str
    recommendations: list[str]


class ExpenseAnalyzerRequest(BaseModel):
    expense_data: str


class ExpenseAnalyzerResponse(BaseModel):
    total_spent: float
    category_breakdown: list[dict]
    monthly_average: float
    top_expenses: list[dict]
    savings_opportunities: list[str]
    budget_recommendations: list[str]


class InterviewEvaluatorRequest(BaseModel):
    interview_notes: str
    job_requirements: str


class InterviewEvaluatorResponse(BaseModel):
    overall_score: int
    technical_score: int
    communication_score: int
    cultural_fit_score: int
    strengths: list[str]
    areas_for_improvement: list[str]
    hiring_recommendation: str
    detailed_feedback: str


class PlacementAssistantRequest(BaseModel):
    student_profile: str
    preferences: str


class PlacementAssistantResponse(BaseModel):
    readiness_score: int
    suggested_companies: list[str]
    skill_gaps: list[str]
    preparation_plan: list[dict]
    interview_tips: list[str]
    resume_suggestions: list[str]


class TranslatePDFRequest(BaseModel):
    document_id: str
    target_language: str


class TranslatePDFResponse(BaseModel):
    translated_content: dict
    target_language: str


class OCRExtractRequest(BaseModel):
    block_id: str
    document_id: str


class OCRExtractResponse(BaseModel):
    block_id: str
    extracted_text: str
    has_table: bool
    structured_data: Optional[dict] = None
    image_path: str
