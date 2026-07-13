import { memo, useCallback, useState } from 'react'
import { clsx } from 'clsx'
import type { DocumentBlock, OCRExtractResponse } from '@/types'
import { useUpdateBlock } from '@/hooks/useEditor'
import { useEditorStore } from '@/store/editorStore'
import { useAI } from '@/components/ai/AIContext'
import { aiApi } from '@/services/api'
import { Sparkles, Lock, ScanLine, Image } from 'lucide-react'

interface EditorBlockProps {
  block: DocumentBlock
  isSelected: boolean
  onSelect: () => void
}

export const EditorBlock = memo(function EditorBlock({ block, isSelected, onSelect }: EditorBlockProps) {
  const updateMutation = useUpdateBlock()
  const { setSelectedBlock } = useAI()
  const [ocrLoading, setOcrLoading] = useState(false)
  const [ocrResult, setOcrResult] = useState<string | null>(null)

  const handleDoubleClick = useCallback(() => {
    setSelectedBlock(block)
  }, [block, setSelectedBlock])

  const pushHistory = useEditorStore((s) => s.pushHistory)

  const handleContentChange = useCallback((e: React.FormEvent<HTMLDivElement>) => {
    const text = (e.target as HTMLDivElement).innerText
    pushHistory('Text edit')
    updateMutation.mutate({
      blockId: block.id,
      data: {
        content: { ...block.content, text },
      },
    })
  }, [block.id, block.content, updateMutation, pushHistory])

  const handleOCR = useCallback(async (e: React.MouseEvent) => {
    e.stopPropagation()
    setOcrLoading(true)
    try {
      const res = await aiApi.extractOCR({ document_id: block.document_id, block_id: block.id })
      setOcrResult(res.data.extracted_text)
    } catch {
      setOcrResult('OCR failed')
    } finally {
      setOcrLoading(false)
    }
  }, [block.document_id, block.id])

  const style: React.CSSProperties = {
    fontFamily: block.style?.font_family || undefined,
    fontSize: block.style?.font_size ? `${block.style.font_size}pt` : undefined,
    color: block.style?.font_color || undefined,
    fontWeight: block.style?.bold ? 'bold' : undefined,
    fontStyle: block.style?.italic ? 'italic' : undefined,
    textAlign: (block.style?.alignment as React.CSSProperties['textAlign']) || undefined,
    lineHeight: block.style?.line_spacing || undefined,
    padding: block.style?.indentation ? `${block.style.indentation}px` : undefined,
  }

  if (block.block_type === 'image') {
    const imgSrc = block.content?.image_path
      ? `/uploads/${block.content.image_path.replace(/\\/g, '/').replace(/^uploads\//, '')}`
      : ''
    return (
      <div
        className={clsx(
          'relative group rounded-lg transition-all duration-150 p-2',
          isSelected ? 'ring-2 ring-[var(--accent)]' : 'hover:ring-1 hover:ring-[var(--border)]'
        )}
        onClick={onSelect}
      >
        {imgSrc ? (
          <img
            src={imgSrc}
            alt={block.content?.alt_text || 'Image'}
            className="max-w-full h-auto rounded"
            style={{ maxHeight: 500 }}
          />
        ) : (
          <div className="flex items-center justify-center h-32 bg-[var(--bg-tertiary)] rounded">
            <Image size={32} className="text-[var(--text-tertiary)]" />
          </div>
        )}
        <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity flex gap-1">
          <button
            onClick={handleOCR}
            disabled={ocrLoading}
            className="p-1.5 rounded-lg bg-[var(--card-bg)] shadow-sm border hover:bg-[var(--bg-tertiary)] text-[var(--text-tertiary)] hover:text-[var(--accent)] disabled:opacity-50"
            title="Extract text (OCR)"
          >
            <ScanLine size={14} className={ocrLoading ? 'animate-spin' : ''} />
          </button>
        </div>
        {ocrResult && (
          <div className="mt-2 p-2 bg-[var(--bg-tertiary)] rounded text-sm">
            <div className="font-semibold text-xs text-[var(--text-secondary)] mb-1">OCR Result:</div>
            <div
              contentEditable
              suppressContentEditableWarning
              onBlur={(e) => {
                const text = (e.target as HTMLDivElement).innerText
                pushHistory('OCR text edit')
                updateMutation.mutate({
                  blockId: block.id,
                  data: {
                    content: { ...block.content, ocr_text: text },
                  },
                })
              }}
              className="outline-none cursor-text"
            >
              {ocrResult}
            </div>
          </div>
        )}
      </div>
    )
  }

  if (block.is_locked) {
    return (
      <div
        className={clsx(
          'relative group rounded-lg transition-all duration-150 cursor-default',
          isSelected && 'ring-2 ring-[var(--accent)] ring-opacity-50'
        )}
        style={style}
      >
        <div className="flex items-center gap-2 text-sm text-[var(--text-tertiary)]">
          <Lock size={12} />
          <span>Locked content</span>
        </div>
        <div className="opacity-75" style={style}>
          {block.content?.text}
        </div>
      </div>
    )
  }

  return (
    <div
      className={clsx(
        'relative group rounded-lg transition-all duration-150',
        isSelected
          ? 'ring-2 ring-[var(--accent)] bg-[var(--accent)]/5'
          : 'hover:ring-1 hover:ring-[var(--border)]'
      )}
      onClick={onSelect}
      onDoubleClick={handleDoubleClick}
    >
      <div className="absolute -left-10 top-1/2 -translate-y-1/2 opacity-0 group-hover:opacity-100 transition-opacity">
        <button
          onClick={handleDoubleClick}
          className="p-1.5 rounded-lg bg-[var(--card-bg)] shadow-sm border hover:bg-[var(--bg-tertiary)] text-[var(--text-tertiary)] hover:text-[var(--accent)]"
          title="AI Edit"
        >
          <Sparkles size={14} />
        </button>
      </div>

      <div
        contentEditable
        suppressContentEditableWarning
        onBlur={handleContentChange}
        className="outline-none cursor-text px-2 py-1 rounded min-h-[1em]"
        style={style}
        dangerouslySetInnerHTML={{
          __html: block.content?.html || block.content?.text?.replace(/\n/g, '<br/>') || '',
        }}
      />
    </div>
  )
})
