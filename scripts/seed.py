"""Seed script to create a demo user and sample documents for testing."""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))

from app.core.database import async_session_factory, init_db
from app.core.security import hash_password
from app.models import *  # noqa: F401, F403 - register all models
from app.models.user import User
from app.models.document import Document, DocumentStatus, DocumentType
from app.models.block import DocumentBlock, BlockType


async def seed():
    await init_db()
    async with async_session_factory() as session:
        # Check if demo user exists
        from sqlalchemy import select
        result = await session.execute(select(User).where(User.email == "demo@templatemind.ai"))
        existing = result.scalar_one_or_none()
        if existing:
            print(f"Demo user already exists: {existing.email}")
            return

        # Create demo user
        user = User(
            email="demo@templatemind.ai",
            password_hash=hash_password("Demo@1234"),
            full_name="John Doe",
            is_verified=True,
        )
        session.add(user)
        await session.flush()
        await session.refresh(user)
        print(f"Created user: {user.email} / password: Demo@1234")

        # Create a sample document
        doc = Document(
            user_id=user.id,
            title="Sample Internship Report",
            original_filename="sample_report.pdf",
            original_file_path="uploads/sample.pdf",
            file_size=245760,
            page_count=3,
            status=DocumentStatus.READY,
            document_type=DocumentType.INTERNSHIP_REPORT,
        )
        session.add(doc)
        await session.flush()
        await session.refresh(doc)

        # Create sample blocks
        blocks_data = [
            (BlockType.TITLE, "Summer Internship Report - AI Research Lab", {"font_family": "Helvetica", "font_size": 24, "bold": True, "alignment": "center"}, {"x": 72, "y": 72, "width": 468, "height": 40, "page_number": 1}),
            (BlockType.SUBTITLE, "Prepared by John Doe", {"font_family": "Helvetica", "font_size": 14, "alignment": "center", "font_color": "#475569"}, {"x": 72, "y": 120, "width": 468, "height": 24, "page_number": 1}),
            (BlockType.HEADING, "1. Executive Summary", {"font_family": "Helvetica", "font_size": 16, "bold": True}, {"x": 72, "y": 180, "width": 468, "height": 28, "page_number": 1}),
            (BlockType.PARAGRAPH, "During the summer of 2024, I had the opportunity to work as an AI Research Intern at TechInnovate Labs. This report summarizes my contributions, learnings, and the projects I undertook during the 12-week program.", {"font_family": "Helvetica", "font_size": 12, "line_spacing": 1.5}, {"x": 72, "y": 216, "width": 468, "height": 72, "page_number": 1}),
            (BlockType.HEADING, "2. Background", {"font_family": "Helvetica", "font_size": 16, "bold": True}, {"x": 72, "y": 300, "width": 468, "height": 28, "page_number": 1}),
            (BlockType.PARAGRAPH, "TechInnovate Labs is a leading research organization specializing in artificial intelligence and machine learning. The internship program is designed to provide hands-on experience with cutting-edge AI technologies and real-world applications.", {"font_family": "Helvetica", "font_size": 12, "line_spacing": 1.5}, {"x": 72, "y": 336, "width": 468, "height": 72, "page_number": 1}),
            (BlockType.HEADING, "3. Projects Undertaken", {"font_family": "Helvetica", "font_size": 16, "bold": True}, {"x": 72, "y": 420, "width": 468, "height": 28, "page_number": 1}),
            (BlockType.HEADING, "3.1 Natural Language Processing Pipeline", {"font_family": "Helvetica", "font_size": 14, "bold": True}, {"x": 72, "y": 456, "width": 468, "height": 24, "page_number": 1}),
            (BlockType.PARAGRAPH, "Developed an end-to-end NLP pipeline for processing customer feedback data. The pipeline included text preprocessing, sentiment analysis using transformer models, and automated report generation. Achieved 94% accuracy on the test dataset.", {"font_family": "Helvetica", "font_size": 12, "line_spacing": 1.5}, {"x": 72, "y": 488, "width": 468, "height": 72, "page_number": 1}),
            (BlockType.HEADER, "TemplateMind AI - Internship Report", {"font_family": "Helvetica", "font_size": 8, "alignment": "center", "font_color": "#94a3b8"}, {"x": 72, "y": 20, "width": 468, "height": 16, "page_number": 1}),
            (BlockType.FOOTER, "Page 1", {"font_family": "Helvetica", "font_size": 8, "alignment": "center", "font_color": "#94a3b8"}, {"x": 72, "y": 760, "width": 468, "height": 16, "page_number": 1}),
        ]

        for i, (bt, text, style, pos) in enumerate(blocks_data):
            block = DocumentBlock(
                document_id=doc.id,
                block_type=bt,
                content={"text": text, "html": f"<p>{text}</p>"},
                style=style,
                position=pos,
                reading_order=i,
            )
            session.add(block)

        await session.commit()
        print(f"Created sample document: {doc.title} with {len(blocks_data)} blocks")
        print("\n--- Login Credentials ---")
        print("Email:    demo@templatemind.ai")
        print("Password: Demo@1234")
        print("------------------------\n")


if __name__ == "__main__":
    asyncio.run(seed())
