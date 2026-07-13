import { useQuery } from '@tanstack/react-query'
import { motion } from 'framer-motion'
import { exportApi } from '@/services/api'
import { Card, Badge } from '@/components/ui'
import { Download, FileText, Clock } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

export function HistoryPage() {
  const { data, isLoading } = useQuery({
    queryKey: ['export-history'],
    queryFn: () => exportApi.history().then((r) => r.data),
  })

  const handleDownload = async (exportId: string) => {
    try {
      const { data: blob } = await exportApi.download(exportId)
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `export-${exportId}`
      a.click()
      window.URL.revokeObjectURL(url)
    } catch {
      // silent
    }
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-[var(--text-primary)]">Export History</h1>
        <p className="text-[var(--text-secondary)] mt-1">Your previously exported documents</p>
      </div>

      {isLoading ? (
        <div className="space-y-3">
          {Array.from({ length: 3 }).map((_, i) => (
            <Card key={i} className="animate-pulse">
              <div className="h-16 bg-[var(--bg-tertiary)] rounded" />
            </Card>
          ))}
        </div>
      ) : data?.items?.length ? (
        <div className="space-y-3">
          {data.items.map((item, i) => (
            <motion.div
              key={item.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
            >
              <Card
                hover
                className="cursor-pointer flex items-center justify-between"
                onClick={() => handleDownload(item.id)}
              >
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-[var(--bg-tertiary)] flex items-center justify-center">
                    <FileText size={20} className="text-[var(--accent)]" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <Badge variant="primary">{item.export_format.toUpperCase()}</Badge>
                      <span className="text-sm text-[var(--text-tertiary)]">
                        {(item.file_size / 1024).toFixed(1)} KB
                      </span>
                    </div>
                    <p className="text-xs text-[var(--text-tertiary)] flex items-center gap-1 mt-1">
                      <Clock size={12} />
                      {formatDistanceToNow(new Date(item.created_at), { addSuffix: true })}
                    </p>
                  </div>
                </div>
                <Download size={18} className="text-[var(--text-secondary)]" />
              </Card>
            </motion.div>
          ))}
        </div>
      ) : (
        <Card className="py-12 text-center">
          <Download size={40} className="mx-auto mb-4 text-[var(--text-tertiary)]" />
          <p className="text-lg font-medium text-[var(--text-primary)] mb-1">No exports yet</p>
          <p className="text-sm text-[var(--text-secondary)]">
            Export a document to see it here
          </p>
        </Card>
      )}
    </div>
  )
}
