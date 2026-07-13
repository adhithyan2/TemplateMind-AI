import { useRef } from 'react'
import { useEditorStore } from '@/store/editorStore'
import { useExportPDF } from '@/hooks/useExport'
import { useQueryClient } from '@tanstack/react-query'
import { Button } from '@/components/ui'
import { editorApi } from '@/services/api'
import {
  ZoomIn,
  ZoomOut,
  Download,
  Sparkles,
  Undo2,
  Redo2,
  ImagePlus,
} from 'lucide-react'

export function EditorToolbar() {
  const fileInputRef = useRef<HTMLInputElement>(null)
  const queryClient = useQueryClient()
  const zoom = useEditorStore((s) => s.zoom)
  const setZoom = useEditorStore((s) => s.setZoom)
  const isAiAssistantOpen = useEditorStore((s) => s.isAiAssistantOpen)
  const setAiAssistantOpen = useEditorStore((s) => s.setAiAssistantOpen)
  const documentId = useEditorStore((s) => s.documentId)
  const undo = useEditorStore((s) => s.undo)
  const redo = useEditorStore((s) => s.redo)
  const historyIndex = useEditorStore((s) => s.historyIndex)
  const historyLength = useEditorStore((s) => s.history.length)
  const exportMutation = useExportPDF()

  return (
    <div className="h-14 border-b bg-[var(--card-bg)] flex items-center justify-between px-4">
      <div className="flex items-center gap-2">
        <button
          onClick={() => setZoom(zoom - 10)}
          className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-secondary)]"
        >
          <ZoomOut size={18} />
        </button>
        <span className="text-sm font-medium text-[var(--text-primary)] w-12 text-center">
          {zoom}%
        </span>
        <button
          onClick={() => setZoom(zoom + 10)}
          className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-secondary)]"
        >
          <ZoomIn size={18} />
        </button>
        <div className="w-px h-6 bg-[var(--border)] mx-2" />
        <button
          onClick={undo}
          disabled={historyIndex <= 0}
          className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-secondary)] disabled:opacity-30 disabled:cursor-not-allowed"
        >
          <Undo2 size={18} />
        </button>
        <button
          onClick={redo}
          disabled={historyIndex >= historyLength - 1}
          className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-secondary)] disabled:opacity-30 disabled:cursor-not-allowed"
        >
          <Redo2 size={18} />
        </button>
      </div>

      <div className="flex items-center gap-2">
        <input
          ref={fileInputRef}
          type="file"
          accept="image/png,image/jpeg,image/gif,image/webp"
          className="hidden"
          onChange={async (e) => {
            const file = e.target.files?.[0]
            if (file && documentId) {
              await editorApi.uploadImage(documentId, file)
              queryClient.invalidateQueries({ queryKey: ['blocks', documentId] })
            }
            e.target.value = ''
          }}
        />
        <Button
          variant="ghost"
          size="sm"
          onClick={() => fileInputRef.current?.click()}
        >
          <ImagePlus size={16} />
          Image
        </Button>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setAiAssistantOpen(!isAiAssistantOpen)}
          className={isAiAssistantOpen ? 'text-[var(--accent)] bg-[var(--accent)]/10' : ''}
        >
          <Sparkles size={16} />
          AI Assistant
        </Button>

        <Button
          variant="primary"
          size="sm"
          isLoading={exportMutation.isPending}
          onClick={() => documentId && exportMutation.mutate(documentId)}
        >
          <Download size={16} />
          Export PDF
        </Button>
      </div>
    </div>
  )
}
