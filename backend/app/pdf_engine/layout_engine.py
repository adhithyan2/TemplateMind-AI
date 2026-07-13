from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.block import DocumentBlock


class LayoutEngine:
    async def adjust_layout(self, block: DocumentBlock, db: AsyncSession):
        old_content = block._original_content if hasattr(block, "_original_content") else None
        if old_content is None:
            return
        old_text = old_content.get("text", "") if isinstance(old_content, dict) else str(old_content)
        new_text = block.content.get("text", "") if isinstance(block.content, dict) else str(block.content)
        if len(new_text) <= len(old_text):
            return
        ratio = len(new_text) / max(len(old_text), 1)
        if ratio <= 1.2:
            return
        siblings = await self._get_siblings(block, db)
        available_space = self._calculate_available_space(block, siblings)
        needed_space = len(new_text) * block.style.get("font_size", 12) * 0.05
        if needed_space <= available_space:
            return
        shrink_factor = min(available_space / max(needed_space, 1), 0.85)
        if shrink_factor >= 0.85:
            style = dict(block.style)
            style["font_size"] = max(style.get("font_size", 12) * shrink_factor, 8)
            block.style = style
        lines_added = int((needed_space - available_space) / 20) + 1
        for _ in range(lines_added):
            await self._shift_down(block, 15, db)

    async def _get_siblings(self, block: DocumentBlock, db: AsyncSession):
        result = await db.execute(
            select(DocumentBlock)
            .where(
                DocumentBlock.document_id == block.document_id,
                DocumentBlock.id != block.id,
            )
            .order_by(DocumentBlock.reading_order)
        )
        return result.scalars().all()

    def _calculate_available_space(self, block: DocumentBlock, siblings: list) -> float:
        current_bottom = block.position.get("y", 0) + block.position.get("height", 0)
        page_height = 792
        margin_bottom = 50
        available = page_height - margin_bottom - current_bottom
        for sibling in siblings:
            if sibling.position.get("page_number", 1) == block.position.get("page_number", 1):
                sibling_top = sibling.position.get("y", 0)
                if sibling_top > current_bottom:
                    available = min(available, sibling_top - current_bottom)
        return max(available, 10)

    async def _shift_down(self, block: DocumentBlock, amount: float, db: AsyncSession):
        siblings = await self._get_siblings(block, db)
        for sibling in siblings:
            if sibling.position.get("page_number", 1) == block.position.get("page_number", 1):
                sibling_pos = dict(sibling.position)
                if sibling_pos.get("y", 0) > block.position.get("y", 0):
                    sibling_pos["y"] = sibling_pos.get("y", 0) + amount
                    sibling.position = sibling_pos

    async def handle_overflow(self, block: DocumentBlock, db: AsyncSession):
        page_height = 792
        margin_bottom = 50
        block_bottom = block.position.get("y", 0) + block.position.get("height", 0)
        if block_bottom > page_height - margin_bottom:
            style = dict(block.style)
            current_size = style.get("font_size", 12)
            new_size = max(current_size * 0.9, 8)
            style["font_size"] = new_size
            block.style = style
            new_height = block.position.get("height", 0) * 0.9
            pos = dict(block.position)
            pos["height"] = new_height
            block.position = pos
