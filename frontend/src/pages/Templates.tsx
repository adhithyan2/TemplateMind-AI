import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { useQuery } from '@tanstack/react-query'
import { templateApi } from '@/services/api'
import { Card, Badge } from '@/components/ui'
import { Layout, TrendingUp } from 'lucide-react'

const categories = [
  { id: '', label: 'All' },
  { id: 'internship', label: 'Internship' },
  { id: 'certificate', label: 'Certificate' },
  { id: 'invoice', label: 'Invoice' },
  { id: 'resume', label: 'Resume' },
  { id: 'proposal', label: 'Proposal' },
  { id: 'report', label: 'Report' },
  { id: 'letter', label: 'Letter' },
]

export function Templates() {
  const navigate = useNavigate()
  const [activeCategory, setActiveCategory] = useState('')
  const { data, isLoading } = useQuery({
    queryKey: ['templates', activeCategory],
    queryFn: () =>
      templateApi.list({ page_size: 50, category: activeCategory || undefined }).then((r) => r.data),
  })

  return (
    <div className="max-w-6xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-[var(--text-primary)]">Templates</h1>
        <p className="text-[var(--text-secondary)] mt-1">Start with a pre-built template</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {categories.map((cat) => (
          <button
            key={cat.id}
            onClick={() => setActiveCategory(cat.id)}
            className={`px-4 py-2 rounded-full text-sm font-medium transition-colors ${
              activeCategory === cat.id
                ? 'bg-[var(--accent)] text-white'
                : 'bg-[var(--bg-tertiary)] text-[var(--text-secondary)] hover:bg-[var(--border)]'
            }`}
          >
            {cat.label}
          </button>
        ))}
      </div>

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {isLoading ? (
          Array.from({ length: 6 }).map((_, i) => (
            <Card key={i} className="animate-pulse">
              <div className="h-40 bg-[var(--bg-tertiary)] rounded-lg mb-4" />
              <div className="h-5 bg-[var(--bg-tertiary)] rounded w-3/4 mb-2" />
              <div className="h-4 bg-[var(--bg-tertiary)] rounded w-1/2" />
            </Card>
          ))
        ) : data?.items?.length ? (
          data.items.map((template, i) => (
            <motion.div
              key={template.id}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.03 }}
            >
              <Card hover className="cursor-pointer" onClick={() => navigate(`/dashboard/editor/new?template=${template.id}`)}>
                <div className="h-40 rounded-lg bg-gradient-to-br from-[var(--accent)]/10 to-violet-500/10 flex items-center justify-center mb-4 border">
                  <Layout size={40} className="text-[var(--accent)]/40" />
                </div>
                <h3 className="font-semibold text-[var(--text-primary)] mb-1">{template.name}</h3>
                <p className="text-sm text-[var(--text-secondary)] line-clamp-2 mb-3">{template.description}</p>
                <div className="flex items-center gap-3 text-xs text-[var(--text-tertiary)]">
                  <Badge variant="primary">{template.category}</Badge>
                  <span className="flex items-center gap-1">
                    <Layout size={12} />
                    {template.page_count} pages
                  </span>
                  <span className="flex items-center gap-1">
                    <TrendingUp size={12} />
                    {template.usage_count} uses
                  </span>
                </div>
              </Card>
            </motion.div>
          ))
        ) : (
          <div className="col-span-full">
            <Card className="py-12 text-center">
              <Layout size={40} className="mx-auto mb-4 text-[var(--text-tertiary)]" />
              <p className="text-lg font-medium text-[var(--text-primary)] mb-1">No templates available</p>
              <p className="text-sm text-[var(--text-secondary)]">Check back later for new templates</p>
            </Card>
          </div>
        )}
      </div>
    </div>
  )
}
