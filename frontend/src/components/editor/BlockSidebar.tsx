import { useEditorStore } from '@/store/editorStore'
import { Card } from '@/components/ui'
import { FileText, Type, Image, Table, Hash, Lock, Unlock } from 'lucide-react'

const blockTypeIcons: Record<string, typeof FileText> = {
  title: Type,
  subtitle: Type,
  heading: Type,
  paragraph: FileText,
  text: FileText,
  list_item: Hash,
  bullet_list: Hash,
  numbered_list: Hash,
  table: Table,
  image: Image,
  header: FileText,
  footer: FileText,
  logo: Image,
  signature: Image,
}

export function BlockSidebar() {
  const blocks = useEditorStore((s) => s.blocks)
  const selectedBlockId = useEditorStore((s) => s.selectedBlockId)
  const selectBlock = useEditorStore((s) => s.selectBlock)
  const updateBlock = useEditorStore((s) => s.updateBlock)

  const selectedBlock = blocks.find((b) => b.id === selectedBlockId)

  return (
    <div className="w-72 border-l bg-[var(--card-bg)] overflow-y-auto">
      {selectedBlock ? (
        <div className="p-4 space-y-4">
          <h3 className="text-sm font-semibold text-[var(--text-primary)]">Block Properties</h3>

          <div>
            <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Type</label>
            <p className="text-sm text-[var(--text-primary)] capitalize">{selectedBlock.block_type}</p>
          </div>

          {selectedBlock.block_type === 'image' ? (
            <>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Width</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.content?.width || 'Auto'} px</p>
              </div>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Height</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.content?.height || 'Auto'} px</p>
              </div>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Alt Text</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.content?.alt_text || 'None'}</p>
              </div>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Format</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.content?.image_ext || 'Unknown'}</p>
              </div>
              {selectedBlock.content?.ocr_text && (
                <div>
                  <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">OCR Text</label>
                  <p className="text-xs text-[var(--text-primary)] line-clamp-3">{selectedBlock.content.ocr_text}</p>
                </div>
              )}
            </>
          ) : (
            <>
              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Font</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.style?.font_family || 'Default'}</p>
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Size</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.style?.font_size || 12}pt</p>
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Alignment</label>
                <p className="text-sm text-[var(--text-primary)] capitalize">{selectedBlock.style?.alignment || 'left'}</p>
              </div>

              <div>
                <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Line Spacing</label>
                <p className="text-sm text-[var(--text-primary)]">{selectedBlock.style?.line_spacing || 1.15}</p>
              </div>
            </>
          )}

          <button
            onClick={() => updateBlock(selectedBlock.id, { is_locked: !selectedBlock.is_locked })}
            className="flex items-center gap-2 text-sm text-[var(--text-secondary)] hover:text-[var(--text-primary)]"
          >
            {selectedBlock.is_locked ? <Lock size={14} /> : <Unlock size={14} />}
            {selectedBlock.is_locked ? 'Unlock block' : 'Lock block'}
          </button>
        </div>
      ) : (
        <div className="p-4">
          <h3 className="text-sm font-semibold text-[var(--text-primary)] mb-3">Document Blocks</h3>
          <div className="space-y-1">
            {blocks.map((block) => {
              const Icon = blockTypeIcons[block.block_type] || FileText
              return (
                <button
                  key={block.id}
                  onClick={() => selectBlock(block.id)}
                  className={`w-full flex items-center gap-2 px-3 py-2 rounded-lg text-xs transition-colors ${
                    block.id === selectedBlockId
                      ? 'bg-[var(--accent)]/10 text-[var(--accent)]'
                      : 'text-[var(--text-secondary)] hover:bg-[var(--bg-tertiary)]'
                  }`}
                >
                  <Icon size={14} />
                  <span className="truncate">
                    {block.content?.text?.slice(0, 30) || block.block_type}
                  </span>
                </button>
              )
            })}
          </div>
        </div>
      )}
    </div>
  )
}
