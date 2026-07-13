import { useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useDocument } from '@/hooks/useDocuments'
import { useDocumentBlocks } from '@/hooks/useEditor'
import { useEditorStore } from '@/store/editorStore'
import { EditorCanvas } from '@/components/editor/EditorCanvas'
import { EditorToolbar } from '@/components/editor/EditorToolbar'
import { BlockSidebar } from '@/components/editor/BlockSidebar'
import { AIAssistant } from '@/components/ai/AIAssistant'
import { AIProvider } from '@/components/ai/AIContext'
import { Skeleton } from '@/components/ui'

export function EditorPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const setDocumentId = useEditorStore((s) => s.setDocumentId)
  const { data: document, isLoading: docLoading, error } = useDocument(id)
  const { isLoading: blocksLoading } = useDocumentBlocks(id)

  useEffect(() => {
    if (id) setDocumentId(id)
    return () => setDocumentId(null)
  }, [id, setDocumentId])

  useEffect(() => {
    if (error) navigate('/dashboard/documents')
  }, [error, navigate])

  if (docLoading) {
    return (
      <div className="h-[calc(100vh-4rem)] flex items-center justify-center">
        <div className="text-center space-y-4">
          <div className="w-16 h-16 rounded-2xl bg-[var(--bg-tertiary)] animate-pulse mx-auto" />
          <p className="text-[var(--text-secondary)]">Loading document...</p>
        </div>
      </div>
    )
  }

  return (
    <AIProvider>
      <div className="h-[calc(100vh-4rem)] flex flex-col">
        <EditorToolbar />
        <div className="flex flex-1 overflow-hidden">
          <EditorCanvas />
          <AIAssistant />
          <BlockSidebar />
        </div>
      </div>
    </AIProvider>
  )
}
