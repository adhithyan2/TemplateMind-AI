import { useState, useCallback } from 'react'
import { useNavigate } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { FileText, Upload, Brain, Download, Clock, TrendingUp, Plus } from 'lucide-react'
import { Card, DropZone, DocumentCardSkeleton } from '@/components/ui'
import { useDocuments, useUploadDocument } from '@/hooks/useDocuments'
import { dashboardApi } from '@/services/api'
import { formatDistanceToNow } from 'date-fns'

export function DashboardHome() {
  const navigate = useNavigate()
  const uploadMutation = useUploadDocument()
  const { data: recentDocs, isLoading } = useDocuments({ page: 1, page_size: 6 })
  const { data: stats } = useQuery({
    queryKey: ['dashboard-stats'],
    queryFn: () => dashboardApi.stats().then((r) => r.data),
    refetchInterval: 30000,
  })
  const [isUploadOpen, setIsUploadOpen] = useState(false)

  const handleDrop = useCallback(async (files: File[]) => {
    const file = files[0]
    if (!file) return
    try {
      const result = await uploadMutation.mutateAsync({ file })
      navigate(`/dashboard/editor/${result.id}`)
    } catch {
      // error handled in hook
    }
  }, [uploadMutation, navigate])

  const statCards = [
    { icon: FileText, label: 'Total Documents', value: recentDocs?.total ?? 0, color: 'from-blue-500 to-blue-600' },
    { icon: Brain, label: 'AI Actions', value: stats?.ai_actions ?? 0, color: 'from-violet-500 to-violet-600' },
    { icon: Download, label: 'Exports', value: stats?.exports ?? 0, color: 'from-emerald-500 to-emerald-600' },
    { icon: Clock, label: 'Hours Saved', value: '—', color: 'from-amber-500 to-amber-600' },
  ]

  return (
    <div className="max-w-6xl mx-auto space-y-8 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-[var(--text-primary)]">Dashboard</h1>
          <p className="text-[var(--text-secondary)] mt-1">Welcome to TemplateMind AI</p>
        </div>
        <button
          onClick={() => setIsUploadOpen(!isUploadOpen)}
          className="btn-primary flex items-center gap-2"
        >
          <Upload size={18} />
          Upload PDF
        </button>
      </div>

      {isUploadOpen && (
        <motion.div
          initial={{ opacity: 0, height: 0 }}
          animate={{ opacity: 1, height: 'auto' }}
          exit={{ opacity: 0, height: 0 }}
        >
          <DropZone onDrop={handleDrop} isUploading={uploadMutation.isPending} />
        </motion.div>
      )}

      <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
        {statCards.map((stat, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
          >
            <Card className="relative overflow-hidden">
              <div className={`absolute top-0 right-0 w-24 h-24 -mr-6 -mt-6 rounded-full bg-gradient-to-br ${stat.color} opacity-10`} />
              <div className="flex items-center gap-4">
                <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${stat.color} flex items-center justify-center`}>
                  <stat.icon size={22} className="text-white" />
                </div>
                <div>
                  <p className="text-2xl font-bold text-[var(--text-primary)]">
                    {typeof stat.value === 'number' ? stat.value : stat.value}
                  </p>
                  <p className="text-sm text-[var(--text-secondary)]">{stat.label}</p>
                </div>
              </div>
            </Card>
          </motion.div>
        ))}
      </div>

      <div>
        <div className="flex items-center justify-between mb-4">
          <h2 className="section-title">Recent Documents</h2>
          <button
            onClick={() => navigate('/dashboard/documents')}
            className="text-sm text-[var(--accent)] hover:underline font-medium"
          >
            View all
          </button>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {isLoading ? (
            Array.from({ length: 3 }).map((_, i) => <DocumentCardSkeleton key={i} />)
          ) : recentDocs?.items?.length ? (
            recentDocs.items.map((doc, i) => (
              <motion.div
                key={doc.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
              >
                <Card
                  hover
                  onClick={() => navigate(`/dashboard/editor/${doc.id}`)}
                  className="cursor-pointer"
                >
                  <div className="flex items-center gap-3 mb-3">
                    <div className="w-10 h-10 rounded-lg bg-[var(--bg-tertiary)] flex items-center justify-center">
                      <FileText size={20} className="text-[var(--accent)]" />
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="font-medium text-[var(--text-primary)] truncate">{doc.title}</p>
                      <p className="text-xs text-[var(--text-tertiary)]">
                        {formatDistanceToNow(new Date(doc.created_at), { addSuffix: true })}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2 text-xs text-[var(--text-secondary)]">
                    <span className="px-2 py-0.5 rounded-full bg-[var(--bg-tertiary)]">
                      {doc.page_count} pages
                    </span>
                    <span className={`px-2 py-0.5 rounded-full ${
                      doc.status === 'ready' ? 'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300' :
                      doc.status === 'processing' ? 'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300' :
                      'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300'
                    }`}>
                      {doc.status}
                    </span>
                  </div>
                </Card>
              </motion.div>
            ))
          ) : (
            <div className="col-span-full">
              <Card className="py-12 text-center">
                <div className="w-16 h-16 rounded-2xl bg-[var(--bg-tertiary)] flex items-center justify-center mx-auto mb-4">
                  <Upload size={28} className="text-[var(--text-tertiary)]" />
                </div>
                <p className="text-lg font-medium text-[var(--text-primary)] mb-1">No documents yet</p>
                <p className="text-sm text-[var(--text-secondary)] mb-4">Upload your first PDF template to get started</p>
                <button onClick={() => setIsUploadOpen(true)} className="btn-primary inline-flex items-center gap-2">
                  <Plus size={18} />
                  Upload Document
                </button>
              </Card>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
