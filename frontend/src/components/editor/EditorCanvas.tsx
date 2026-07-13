import { useCallback } from 'react'
import { motion } from 'framer-motion'
import { useEditorStore } from '@/store/editorStore'
import { EditorBlock } from './EditorBlock'

export function EditorCanvas() {
  const blocks = useEditorStore((s) => s.blocks)
  const zoom = useEditorStore((s) => s.zoom)
  const selectedBlockId = useEditorStore((s) => s.selectedBlockId)
  const selectBlock = useEditorStore((s) => s.selectBlock)

  const handleCanvasClick = useCallback((e: React.MouseEvent) => {
    if (e.target === e.currentTarget) selectBlock(null)
  }, [selectBlock])

  return (
    <div className="flex-1 overflow-auto bg-[var(--bg-secondary)]" onClick={handleCanvasClick}>
      <div className="flex justify-center p-8 min-h-full">
        <motion.div
          className="w-[210mm] min-h-[297mm] bg-white shadow-2xl rounded-sm origin-top"
          style={{
            transform: `scale(${zoom / 100})`,
            transformOrigin: 'top center',
          }}
        >
          {blocks.length === 0 ? (
            <div className="flex items-center justify-center h-full min-h-[500px] text-[var(--text-tertiary)]">
              <p>No blocks loaded. Upload a document to get started.</p>
            </div>
          ) : (
            <div className="p-8 space-y-2">
              {blocks.map((block, index) => (
                <EditorBlock
                  key={block.id}
                  block={block}
                  isSelected={block.id === selectedBlockId}
                  onSelect={() => selectBlock(block.id)}
                />
              ))}
            </div>
          )}
        </motion.div>
      </div>
    </div>
  )
}
