import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { FileText, Upload, Search, Trash2, ExternalLink, Clock } from 'lucide-react'
import { Card, DropZone, Button, DocumentCardSkeleton, Badge } from '@/components/ui'
import { useDocuments, useUploadDocument, useDeleteDocument } from '@/hooks/useDocuments'
import { formatDistanceToNow } from 'date-fns'

export function Documents() {
  const navigate = useNavigate()
  const [search, setSearch] = useState('')
  const [showUpload, setShowUpload] = useState(false)
  const uploadMutation = useUploadDocument()
  const deleteMutation = useDeleteDocument()
  const { data, isLoading } = useDocuments({ page: 1, page_size: 50 })

  const handleDrop = useCallback(async (files: File[]) => {
    const file = files[0]
    if (!file) return
    try {
      const result = await uploadMutation.mutateAsync({ file })
      navigate(`/dashboard/editor/${result.id}`)
    } catch { /* handled */ }
  }, [uploadMutation, navigate])

  const filtered = data?.items?.filter((doc) =>
    doc.title.toLowerCase().includes(search.toLowerCase()) ||
    doc.original_filename.toLowerCase().includes(search.toLowerCase())
  ) ?? []

  const statusVariant = (status: string) => {
    switch (status) {
      case 'ready': return 'success'
      case 'processing': return 'warning'
      case 'error': return 'error'
      default: return 'default'
    }
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[var(--text-primary)]">My Documents</h1>
          <p className="text-[var(--text-secondary)] mt-1">Manage your PDF templates</p>
        </div>
        <Button onClick={() => setShowUpload(!showUpload)}>
          <Upload size={18} />
          Upload
        </Button>
      </div>

      {showUpload && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
        >
          <DropZone onDrop={handleDrop} isUploading={uploadMutation.isPending} />
        </motion.div>
      )}

      <div className="relative">
        <Search size={18} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-[var(--text-tertiary)]" />
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="input-field pl-10"
          placeholder="Search documents..."
        />
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {isLoading ? (
          Array.from({ length: 6 }).map((_, i) => <DocumentCardSkeleton key={i} />)
        ) : filtered.length ? (
          filtered.map((doc, i) => (
            <motion.div
              key={doc.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
            >
              <Card className="group">
                <div
                  className="flex items-center gap-3 mb-3 cursor-pointer"
                  onClick={() => navigate(`/dashboard/editor/${doc.id}`)}
                >
                  <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-[var(--accent)]/20 to-violet-500/20 flex items-center justify-center">
                    <FileText size={22} className="text-[var(--accent)]" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-[var(--text-primary)] truncate group-hover:text-[var(--accent)] transition-colors">
                      {doc.title}
                    </p>
                    <p className="text-xs text-[var(--text-tertiary)] truncate">{doc.original_filename}</p>
                  </div>
                </div>

                <div className="flex items-center gap-2 text-xs text-[var(--text-secondary)] mb-3">
                  <Badge variant={statusVariant(doc.status)}>{doc.status}</Badge>
                  <span className="flex items-center gap-1">
                    <FileText size={12} />
                    {doc.page_count} pages
                  </span>
                  <span className="flex items-center gap-1">
                    <Clock size={12} />
                    {formatDistanceToNow(new Date(doc.created_at), { addSuffix: true })}
                  </span>
                </div>

                <div className="flex items-center gap-2 pt-3 border-t">
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => navigate(`/dashboard/editor/${doc.id}`)}
                    className="flex-1"
                  >
                    <ExternalLink size={14} />
                    Edit
                  </Button>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => {
                      if (confirm('Delete this document?')) {
                        deleteMutation.mutate(doc.id)
                      }
                    }}
                    className="text-red-500 hover:text-red-600 hover:bg-red-50 dark:hover:bg-red-900/20"
                  >
                    <Trash2 size={14} />
                  </Button>
                </div>
              </Card>
            </motion.div>
          ))
        ) : (
          <div className="col-span-full">
            <Card className="py-12 text-center">
              <FileText size={40} className="mx-auto mb-4 text-[var(--text-tertiary)]" />
              <p className="text-lg font-medium text-[var(--text-primary)] mb-1">No documents found</p>
              <p className="text-sm text-[var(--text-secondary)]">
                {search ? 'Try a different search term' : 'Upload your first PDF to get started'}
              </p>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}
