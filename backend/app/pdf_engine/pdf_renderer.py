import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Image,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from app.models.block import DocumentBlock, BlockType


class PDFRenderer:
    ALIGNMENT_MAP = {
        "left": TA_LEFT,
        "center": TA_CENTER,
        "right": TA_RIGHT,
        "justify": TA_JUSTIFY,
    }

    async def render(self, document_id: str, output_path: str, db: AsyncSession) -> dict:
        result = await db.execute(
            select(DocumentBlock)
            .where(DocumentBlock.document_id == document_id)
            .order_by(DocumentBlock.reading_order)
        )
        blocks = result.scalars().all()
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            topMargin=0.5 * inch,
            bottomMargin=0.5 * inch,
            leftMargin=0.75 * inch,
            rightMargin=0.75 * inch,
        )
        styles = getSampleStyleSheet()
        story = []
        current_page = 1
        for block in blocks:
            if block.position.get("page_number", 1) > current_page:
                story.append(PageBreak())
                current_page = block.position.get("page_number", 1)
            element = self._create_element(block, styles)
            if element:
                story.append(element)
        doc.build(story)
        file_size = os.path.getsize(output_path)
        return {"file_path": output_path, "file_size": file_size}

    def _create_element(self, block: DocumentBlock, styles):
        block_type = block.block_type
        content = block.content or {}
        style_data = block.style or {}
        if block_type in (
            BlockType.TITLE,
            BlockType.SUBTITLE,
            BlockType.HEADING,
            BlockType.PARAGRAPH,
            BlockType.TEXT,
            BlockType.LIST_ITEM,
            BlockType.HEADER,
            BlockType.FOOTER,
            BlockType.PLACEHOLDER,
        ):
            return self._create_paragraph(block, content, style_data, styles)
        if block_type in (BlockType.BULLET_LIST, BlockType.NUMBERED_LIST):
            return self._create_list(block, content, style_data, styles)
        if block_type == BlockType.TABLE:
            return self._create_table(block, content, style_data)
        if block_type in (BlockType.IMAGE, BlockType.LOGO, BlockType.SIGNATURE, BlockType.QR_CODE):
            return self._create_image(block, content, style_data)
        return None

    def _create_paragraph(self, block: DocumentBlock, content: dict, style_data: dict, styles):
        text = content.get("text", "")
        if not text:
            return None
        font_size = style_data.get("font_size", 12)
        font_family = style_data.get("font_family", "Helvetica")
        font_color = style_data.get("font_color", "#000000")
        alignment = self.ALIGNMENT_MAP.get(style_data.get("alignment", "left"), TA_LEFT)
        bold = style_data.get("bold", False)
        italic = style_data.get("italic", False)
        name = f"block_{block.id[:8]}"
        para_style = ParagraphStyle(
            name,
            fontName=self._get_font_name(font_family, bold, italic),
            fontSize=font_size,
            textColor=HexColor(font_color),
            alignment=alignment,
            leading=font_size * (style_data.get("line_spacing", 1.15)),
            spaceBefore=style_data.get("paragraph_spacing", 6),
            spaceAfter=style_data.get("paragraph_spacing", 6),
            leftIndent=style_data.get("indentation", 0),
        )
        safe_text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        safe_text = safe_text.replace("\n", "<br/>")
        return Paragraph(safe_text, para_style)

    def _create_list(self, block: DocumentBlock, content: dict, style_data: dict, styles):
        items = content.get("items", [])
        if not items:
            return None
        is_ordered = block.block_type == BlockType.NUMBERED_LIST
        elements = []
        for i, item in enumerate(items):
            prefix = f"{i + 1}. " if is_ordered else "\u2022 "
            text = f"{prefix}{item.get('text', '')}"
            para_style = ParagraphStyle(
                f"list_{block.id[:8]}_{i}",
                fontName="Helvetica",
                fontSize=style_data.get("font_size", 12),
                leftIndent=20,
                spaceBefore=2,
                spaceAfter=2,
            )
            elements.append(Paragraph(text.replace("\n", "<br/>"), para_style))
        return KeepTogether(elements)

    def _create_table(self, block: DocumentBlock, content: dict, style_data: dict):
        rows = content.get("rows", [])
        if not rows:
            return None
        headers = content.get("headers", rows[0] if rows else [])
        data = [headers] + rows[1:] if len(rows) > 1 else [headers]
        table = Table(data, repeatRows=1)
        table_style = TableStyle([
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), style_data.get("font_size", 10)),
            ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
            ("BACKGROUND", (0, 0), (-1, 0), HexColor("#F5F5F5")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
        table.setStyle(table_style)
        return table

    def _create_image(self, block: DocumentBlock, content: dict, style_data: dict):
        image_path = content.get("image_path", "")
        if not image_path or not os.path.exists(image_path):
            return None
        img = Image(image_path)
        width = content.get("width", 100)
        height = content.get("height", 100)
        img.drawWidth = width
        img.drawHeight = height
        return img

    def _get_font_name(self, font_family: str, bold: bool, italic: bool) -> str:
        if bold and italic:
            return "Helvetica-BoldOblique"
        if bold:
            return "Helvetica-Bold"
        if italic:
            return "Helvetica-Oblique"
        return "Helvetica"
