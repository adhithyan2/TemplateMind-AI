import json
import asyncio
import google.generativeai as genai
from typing import Optional, Any
from app.core.config import settings


class GeminiService:
    def __init__(self):
        genai.configure(api_key=settings.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(settings.GEMINI_MODEL)

    async def process_content(
        self,
        content: dict,
        action_type: str,
        tone: Optional[str] = None,
        custom_prompt: Optional[str] = None,
        style: Optional[dict] = None,
    ) -> dict:
        text = content.get("text", "")
        prompt = self._build_action_prompt(text, action_type, tone, custom_prompt, style)
        response = await self._generate(prompt)
        content["text"] = response
        content["html"] = self._text_to_html(response, style or {})
        return content

    async def generate_section(
        self,
        section_title: str,
        context: Optional[str] = None,
        style: Optional[dict] = None,
    ) -> dict:
        prompt = f"""Generate content for a document section titled "{section_title}".
        Context: {context or 'General professional document'}
        Style: Maintain formal professional tone.
        Generate well-structured paragraphs with proper formatting."""
        response = await self._generate(prompt)
        return {
            "text": response,
            "html": self._text_to_html(response, style or {}),
        }

    async def suggest_improvements(self, blocks: list) -> list[dict]:
        suggestions = []
        for block in blocks:
            text = (block.content or {}).get("text", "")
            if not text or len(text) < 20:
                continue
            prompt = f"""Analyze this text for improvements:
            "{text[:500]}"
            Check: grammar, clarity, consistency, formatting issues.
            Return a JSON array of suggestions with: type, message, severity (low/medium/high), original, suggestion."""
            response = await self._generate(prompt)
            try:
                parsed = json.loads(response)
                for s in parsed:
                    s["block_id"] = block.id
                    suggestions.append(s)
            except (json.JSONDecodeError, TypeError):
                suggestions.append({
                    "block_id": block.id,
                    "suggestion_type": "general",
                    "message": response[:200],
                    "severity": "low",
                    "original": text[:100],
                    "suggestion": response[:200],
                })
        return suggestions

    async def auto_fill_fields(self, placeholders: list, metadata: dict) -> list[dict]:
        filled = []
        for placeholder in placeholders:
            label = (placeholder.content or {}).get("label", "field")
            prompt = f"""Generate appropriate content for a document field labeled "{label}".
            Document context: {metadata.get('title', 'General document')}
            Return just the text content, no explanation."""
            response = await self._generate(prompt)
            placeholder.content["text"] = response
            filled.append(placeholder.content)
        return filled

    async def resume_analyzer(self, resume_text: str) -> dict:
        prompt = f"""Analyze this resume and return a JSON object with:
        - overall_score (0-100)
        - summary (2-3 sentence analysis)
        - strengths (list of strings)
        - weaknesses (list of strings)
        - missing_keywords (list of strings)
        - suggestions (list of strings)
        
        Resume:
        {resume_text[:3000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"overall_score": 0, "summary": response[:300], "strengths": [], "weaknesses": [], "missing_keywords": [], "suggestions": []}

    async def ats_score(self, resume_text: str, job_description: str) -> dict:
        prompt = f"""Compare this resume against the job description and return a JSON object with:
        - ats_score (0-100)
        - keyword_match (percentage)
        - missing_skills (list of strings)
        - matched_skills (list of strings)
        - format_score (0-100)
        - recommendations (list of strings)
        
        Resume:
        {resume_text[:2000]}
        
        Job Description:
        {job_description[:2000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"ats_score": 0, "keyword_match": 0, "missing_skills": [], "matched_skills": [], "format_score": 0, "recommendations": []}

    async def grammar_analysis(self, text: str) -> dict:
        prompt = f"""Analyze this text for grammar and spelling issues. Return a JSON object with:
        - error_count (integer)
        - readability_score (0-100)
        - issues (array of objects with: type, word, position, suggestion, severity)
        - overall_assessment (string)
        
        Text:
        {text[:3000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"error_count": 0, "readability_score": 50, "issues": [], "overall_assessment": response[:200]}

    async def keyword_analysis(self, text: str) -> dict:
        prompt = f"""Extract and analyze keywords from this text. Return a JSON object with:
        - keywords (array of {word, frequency, relevance})
        - industry_tags (array of strings)
        - suggested_keywords (array of strings)
        
        Text:
        {text[:3000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"keywords": [], "industry_tags": [], "suggested_keywords": []}

    async def job_match(self, resume_text: str, job_description: str) -> dict:
        prompt = f"""Analyze how well this resume matches the job. Return a JSON object with:
        - match_percentage (0-100)
        - matched_qualifications (list of strings)
        - missing_qualifications (list of strings)
        - experience_match (0-100)
        - education_match (0-100)
        - skills_match (0-100)
        - detailed_feedback (string)
        
        Resume:
        {resume_text[:2000]}
        
        Job:
        {job_description[:2000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"match_percentage": 0, "matched_qualifications": [], "missing_qualifications": [], "experience_match": 0, "education_match": 0, "skills_match": 0, "detailed_feedback": response[:200]}

    async def generate_cover_letter(self, resume_text: str, job_title: str, company: str, job_description: str) -> str:
        prompt = f"""Generate a professional cover letter based on this information:
        
        Resume:
        {resume_text[:2000]}
        
        Job Title: {job_title}
        Company: {company}
        Job Description: {job_description[:1500]}
        
        Generate a complete, well-formatted cover letter. Address it to the hiring manager.
        Include specific details from the resume and job description."""
        return await self._generate(prompt)

    async def study_planner(self, subject: str, duration_weeks: int, topics: str, hours_per_week: int) -> dict:
        prompt = f"""Create a study plan. Return a JSON object with:
        - weekly_plan (array of {week, topics, hours, milestones})
        - recommended_resources (array of strings)
        - tips (array of strings)
        
        Subject: {subject}
        Duration: {duration_weeks} weeks
        Topics: {topics}
        Hours per week: {hours_per_week}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"weekly_plan": [], "recommended_resources": [], "tips": []}

    async def attendance_analytics(self, attendance_data: str) -> dict:
        prompt = f"""Analyze this attendance data. Return a JSON object with:
        - overall_percentage (float)
        - total_classes (int)
        - attended (int)
        - missed (int)
        - monthly_breakdown (array of {month, total, attended, percentage})
        - status (string: good/warning/critical)
        - recommendations (list of strings)
        
        Data:
        {attendance_data[:3000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"overall_percentage": 0, "total_classes": 0, "attended": 0, "missed": 0, "monthly_breakdown": [], "status": "unknown", "recommendations": []}

    async def expense_analyzer(self, expense_data: str) -> dict:
        prompt = f"""Analyze this expense data. Return a JSON object with:
        - total_spent (float)
        - category_breakdown (array of {category, amount, percentage})
        - monthly_average (float)
        - top_expenses (array of {description, amount, date})
        - savings_opportunities (list of strings)
        - budget_recommendations (list of strings)
        
        Data:
        {expense_data[:3000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"total_spent": 0, "category_breakdown": [], "monthly_average": 0, "top_expenses": [], "savings_opportunities": [], "budget_recommendations": []}

    async def interview_evaluator(self, interview_notes: str, job_requirements: str) -> dict:
        prompt = f"""Evaluate this interview. Return a JSON object with:
        - overall_score (0-100)
        - technical_score (0-100)
        - communication_score (0-100)
        - cultural_fit_score (0-100)
        - strengths (list of strings)
        - areas_for_improvement (list of strings)
        - hiring_recommendation (string)
        - detailed_feedback (string)
        
        Interview Notes:
        {interview_notes[:2000]}
        
        Job Requirements:
        {job_requirements[:2000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"overall_score": 0, "technical_score": 0, "communication_score": 0, "cultural_fit_score": 0, "strengths": [], "areas_for_improvement": [], "hiring_recommendation": "Unable to evaluate", "detailed_feedback": response[:200]}

    async def placement_assistant(self, student_profile: str, preferences: str) -> dict:
        prompt = f"""Analyze this student's profile for placement preparation. Return a JSON object with:
        - readiness_score (0-100)
        - suggested_companies (array of strings)
        - skill_gaps (array of strings)
        - preparation_plan (array of {week, focus_area, tasks})
        - interview_tips (array of strings)
        - resume_suggestions (array of strings)
        
        Profile:
        {student_profile[:2000]}
        
        Preferences:
        {preferences[:1000]}"""
        response = await self._generate(prompt)
        try:
            return json.loads(response)
        except (json.JSONDecodeError, TypeError):
            return {"readiness_score": 0, "suggested_companies": [], "skill_gaps": [], "preparation_plan": [], "interview_tips": [], "resume_suggestions": []}

    async def extract_image_text(self, image_path: str) -> dict:
        try:
            import PIL.Image
            img = PIL.Image.open(image_path)
            vision_model = genai.GenerativeModel("gemini-1.5-flash")
            prompt = (
                "Extract all text content from this image. "
                "If it's a table, preserve the tabular structure. "
                "If it contains structured data, return it in a structured format. "
                "Return a JSON with: text (full extracted text), has_table (bool), "
                "structured_data (dict if table/structure, otherwise null)."
            )
            response = await asyncio.to_thread(
                vision_model.generate_content, [prompt, img]
            )
            raw = response.text
            cleaned = raw.strip().removeprefix("```json").removesuffix("```").strip()
            try:
                return json.loads(cleaned)
            except (json.JSONDecodeError, TypeError):
                return {"text": cleaned, "has_table": False, "structured_data": None}
        except ImportError:
            return {"text": "", "has_table": False, "structured_data": None, "error": "PIL not installed"}
        except Exception as e:
            return {"text": "", "has_table": False, "structured_data": None, "error": str(e)}

    async def translate_pdf(self, text: str, target_language: str) -> str:
        prompt = f"""Translate the following text to {target_language}.
        Preserve all formatting, line breaks, and structure.
        Return only the translated text.
        
        Text:
        {text[:3000]}"""
        return await self._generate(prompt)

    def _build_action_prompt(
        self,
        text: str,
        action_type: str,
        tone: Optional[str],
        custom_prompt: Optional[str],
        style: Optional[dict],
    ) -> str:
        base = f"Original text:\n{text}\n\n"
        tone_guide = {
            "formal": "Use formal, professional language.",
            "academic": "Use academic language with proper structure.",
            "business": "Use concise business language.",
            "technical": "Use technical terminology precisely.",
            "friendly": "Use warm, approachable language.",
        }
        tone_instr = tone_guide.get(tone, "") if tone else ""
        action_map = {
            "rewrite": "Rewrite this text while preserving all information.",
            "grammar_correct": "Fix grammar and spelling errors only. Preserve all content.",
            "simplify": "Simplify this text to be more readable and concise.",
            "expand": "Expand this text with more details and examples.",
            "shorten": "Shorten this text while preserving key information.",
            "summarize": "Summarize this text to its essential points.",
            "improve_writing": "Improve the writing quality and flow.",
        }
        action_instr = action_map.get(action_type, action_type)
        style_instr = ""
        if style:
            if style.get("bold"):
                style_instr += " Use bold for emphasis where appropriate."
            alignment = style.get("alignment", "left")
            style_instr += f" Maintain {alignment} alignment."
        custom = f"\nAdditional instruction: {custom_prompt}" if custom_prompt else ""
        return f"""{base}
        Action: {action_instr}
        {tone_instr}
        {style_instr}
        {custom}
        Return only the modified text without any explanation or metadata."""

    async def _generate(self, prompt: str) -> str:
        try:
            response = await asyncio.to_thread(self.model.generate_content, prompt)
            return response.text
        except Exception as e:
            return f"[AI processing unavailable: {str(e)}]"

    def _text_to_html(self, text: str, style: dict) -> str:
        font_size = style.get("font_size", 12)
        font_family = style.get("font_family", "Helvetica")
        font_color = style.get("font_color", "#000000")
        bold = "font-weight: bold;" if style.get("bold") else ""
        italic = "font-style: italic;" if style.get("italic") else ""
        alignment = f"text-align: {style.get('alignment', 'left')};"
        style_str = f"font-family: {font_family}; font-size: {font_size}pt; color: {font_color}; {bold}{italic}{alignment}"
        paragraphs = text.strip().split("\n\n")
        html_parts = []
        for para in paragraphs:
            if para.strip():
                safe = para.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                safe = safe.replace("\n", "<br/>")
                html_parts.append(f'<p style="{style_str}">{safe}</p>')
        return "".join(html_parts)
