import os
import uuid
import fitz
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.block import DocumentBlock, BlockType
from app.core.config import settings


class DocumentProcessor:
    async def process(self, document_id: str, file_path: str, db: AsyncSession) -> dict:
        doc = fitz.open(file_path)
        page_count = len(doc)
        metadata = {
            "title": doc.metadata.get("title", ""),
            "author": doc.metadata.get("author", ""),
            "subject": doc.metadata.get("subject", ""),
            "keywords": doc.metadata.get("keywords", ""),
            "page_count": page_count,
            "page_width": doc[0].rect.width if page_count > 0 else 0,
            "page_height": doc[0].rect.height if page_count > 0 else 0,
        }
        reading_order = 0
        for page_num in range(page_count):
            page = doc[page_num]
            page_images = self._save_page_images(doc, page, page_num, document_id)
            blocks = page.get_text("dict")["blocks"]
            for block in blocks:
                block_type = self._classify_block(block)
                content = self._extract_content(block, block_type, page_images)
                style = self._extract_style(block)
                position = {
                    "x": block["bbox"][0],
                    "y": block["bbox"][1],
                    "width": block["bbox"][2] - block["bbox"][0],
                    "height": block["bbox"][3] - block["bbox"][1],
                    "page_number": page_num + 1,
                    "rotation": 0,
                }
                db_block = DocumentBlock(
                    document_id=document_id,
                    block_type=block_type,
                    content=content,
                    style=style,
                    position=position,
                    reading_order=reading_order,
                    confidence=0.95,
                )
                db.add(db_block)
                reading_order += 1
        doc.close()
        return {
            "page_count": page_count,
            "metadata": metadata,
            "document_type": self._detect_document_type(metadata),
        }

    def _classify_block(self, block: dict) -> BlockType:
        block_type = block.get("type", 0)
        if block_type == 1:
            return BlockType.IMAGE
        lines = block.get("lines", [])
        if not lines:
            return BlockType.PARAGRAPH
        text = " ".join(
            span.get("text", "")
            for line in lines
            for span in line.get("spans", [])
        ).strip()
        if not text:
            return BlockType.PARAGRAPH
        first_span = lines[0].get("spans", [{}])[0] if lines else {}
        font_size = first_span.get("size", 12)
        flags = first_span.get("flags", 0)
        is_bold = bool(flags & 2)
        page_height = block.get("bbox", [0, 0, 0, 1000])[3]
        # Detect header/footer by position
        if block["bbox"][1] < 50:
            return BlockType.HEADER
        if block["bbox"][3] > page_height - 50:
            return BlockType.FOOTER
        # Detect titles
        if font_size >= 18 and is_bold:
            return BlockType.TITLE
        if font_size >= 14 and is_bold:
            return BlockType.HEADING
        if font_size >= 12 and is_bold:
            return BlockType.SUBTITLE
        if len(text) < 100 and len(text.split("\n")) > 1:
            return BlockType.LIST_ITEM
        return BlockType.PARAGRAPH

    def _extract_content(self, block: dict, block_type: BlockType, page_images: list[dict] | None = None) -> dict:
        if block_type == BlockType.IMAGE:
            image_index = block.get("number", 0)
            saved = None
            if page_images and image_index < len(page_images):
                saved = page_images[image_index]
            return {
                "image_index": image_index,
                "image_path": saved["path"] if saved else "",
                "image_ext": saved["ext"] if saved else "",
                "width": block["bbox"][2] - block["bbox"][0],
                "height": block["bbox"][3] - block["bbox"][1],
                "alt_text": "",
                "ocr_text": "",
            }
        lines = block.get("lines", [])
        spans_data = []
        full_text = []
        for line in lines:
            line_text = []
            for span in line.get("spans", []):
                spans_data.append({
                    "text": span.get("text", ""),
                    "font": span.get("font", ""),
                    "size": span.get("size", 12),
                    "flags": span.get("flags", 0),
                    "color": span.get("color", 0),
                })
                line_text.append(span.get("text", ""))
            full_text.append(" ".join(line_text))
        return {
            "text": "\n".join(full_text),
            "spans": spans_data,
            "html": self._generate_html(spans_data),
        }

    def _extract_style(self, block: dict) -> dict:
        lines = block.get("lines", [])
        if not lines:
            return {}
        spans = lines[0].get("spans", [{}])
        first_span = spans[0] if spans else {}
        flags = first_span.get("flags", 0)
        return {
            "font_family": first_span.get("font", ""),
            "font_size": first_span.get("size", 12),
            "font_color": f"#{first_span.get('color', 0):06x}",
            "bold": bool(flags & 2),
            "italic": bool(flags & 1),
            "underline": bool(flags & 4),
            "alignment": self._detect_alignment(block),
            "line_spacing": 1.15,
            "paragraph_spacing": 6.0,
            "indentation": 0,
        }

    def _detect_alignment(self, block: dict) -> str:
        bbox = block.get("bbox", [0, 0, 612, 792])
        page_width = 612
        block_width = bbox[2] - bbox[0]
        left_margin = bbox[0]
        right_margin = page_width - bbox[2]
        if left_margin < 20:
            return "left"
        if right_margin < 20:
            return "right"
        if abs(left_margin - right_margin) < 5:
            return "center"
        return "left"

    def _generate_html(self, spans: list[dict]) -> str:
        html_parts = []
        for span in spans:
            text = span.get("text", "")
            if not text:
                continue
            style_parts = []
            font = span.get("font", "")
            size = span.get("size", 12)
            color = span.get("color", 0)
            flags = span.get("flags", 0)
            style_parts.append(f"font-family: {font}")
            style_parts.append(f"font-size: {size}pt")
            style_parts.append(f"color: #{color:06x}")
            if flags & 2:
                style_parts.append("font-weight: bold")
            if flags & 1:
                style_parts.append("font-style: italic")
            if flags & 4:
                style_parts.append("text-decoration: underline")
            style_str = "; ".join(style_parts)
            html_parts.append(f'<span style="{style_str}">{text}</span>')
        return "".join(html_parts)

    def _save_page_images(self, doc: fitz.Document, page, page_num: int, doc_id: str) -> list[dict]:
        images_dir = os.path.join(settings.UPLOAD_DIR, "images", doc_id)
        os.makedirs(images_dir, exist_ok=True)
        image_list = page.get_images(full=True)
        saved = []
        for idx, img in enumerate(image_list):
            xref = img[0]
            base_image = doc.extract_image(xref)
            image_bytes = base_image["image"]
            ext = base_image["ext"]
            filename = f"page{page_num}_img{idx}_{uuid.uuid4().hex[:8]}.{ext}"
            filepath = os.path.join(images_dir, filename)
            with open(filepath, "wb") as f:
                f.write(image_bytes)
            saved.append({"xref": xref, "path": filepath.replace("\\", "/"), "ext": ext})
        return saved

    def _detect_document_type(self, metadata: dict) -> str:
        title = (metadata.get("title", "") + " " + metadata.get("subject", "")).lower()
        keywords = metadata.get("keywords", "").lower()
        if any(k in title or k in keywords for k in ["internship", "intern"]):
            return "internship_report"
        if any(k in title or k in keywords for k in ["certificate", "certification"]):
            return "certificate"
        if any(k in title or k in keywords for k in ["invoice", "bill"]):
            return "invoice"
        if any(k in title or k in keywords for k in ["resume", "cv", "curriculum"]):
            return "resume"
        if any(k in title or k in keywords for k in ["offer", "appointment", "joining"]):
            return "offer_letter"
        if any(k in title or k in keywords for k in ["proposal", "business"]):
            return "business_proposal"
        if any(k in title or k in keywords for k in ["assignment"]):
            return "assignment"
        return "other"
