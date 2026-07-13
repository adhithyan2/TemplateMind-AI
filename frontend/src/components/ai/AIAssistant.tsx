import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useEditorStore } from '@/store/editorStore'
import { useAIAction, useAISuggestions, useAIAutoFill } from '@/hooks/useAI'
import { Button } from '@/components/ui'
import { useAI } from './AIContext'
import {
  Sparkles,
  CheckCircle2,
  BookOpen,
  Shrink,
  Maximize2,
  FileText,
  Wand2,
  X,
  MessageSquare,
  ChevronDown,
} from 'lucide-react'

const actions = [
  { id: 'rewrite', icon: Wand2, label: 'Rewrite', desc: 'Rewrite while preserving meaning' },
  { id: 'grammar_correct', icon: CheckCircle2, label: 'Fix Grammar', desc: 'Correct grammar and spelling' },
  { id: 'simplify', icon: Shrink, label: 'Simplify', desc: 'Make text more readable' },
  { id: 'expand', icon: Maximize2, label: 'Expand', desc: 'Add more details' },
  { id: 'shorten', icon: FileText, label: 'Shorten', desc: 'Make text concise' },
  { id: 'summarize', icon: BookOpen, label: 'Summarize', desc: 'Extract key points' },
]

const tones = [
  { id: 'formal', label: 'Formal' },
  { id: 'academic', label: 'Academic' },
  { id: 'business', label: 'Business' },
  { id: 'technical', label: 'Technical' },
  { id: 'friendly', label: 'Friendly' },
]

export function AIAssistant() {
  const isOpen = useEditorStore((s) => s.isAiAssistantOpen)
  const setOpen = useEditorStore((s) => s.setAiAssistantOpen)
  const documentId = useEditorStore((s) => s.documentId)
  const selectedBlockId = useEditorStore((s) => s.selectedBlockId)
  const blocks = useEditorStore((s) => s.blocks)

  const aiAction = useAIAction()
  const aiSuggestions = useAISuggestions()
  const aiAutoFill = useAIAutoFill()

  const [activeAction, setActiveAction] = useState<string | null>(null)
  const [activeTone, setActiveTone] = useState<string | null>(null)
  const [customPrompt, setCustomPrompt] = useState('')
  const [showTones, setShowTones] = useState(false)

  const selectedBlock = blocks.find((b) => b.id === selectedBlockId)

  const handleAction = async (actionId: string) => {
    if (!documentId || !selectedBlockId) return
    setActiveAction(actionId)
    await aiAction.mutateAsync({
      document_id: documentId,
      block_id: selectedBlockId,
      action_type: actionId,
      tone: activeTone || undefined,
      custom_prompt: customPrompt || undefined,
    })
    setActiveAction(null)
    setCustomPrompt('')
  }

  const handleSuggest = async () => {
    if (!documentId) return
    await aiSuggestions.mutateAsync({ document_id: documentId })
  }

  const handleAutoFill = async () => {
    if (!documentId) return
    await aiAutoFill.mutateAsync(documentId)
  }

  return (
    <AnimatePresence>
      {isOpen && (
        <motion.div
          initial={{ width: 0, opacity: 0 }}
          animate={{ width: 360, opacity: 1 }}
          exit={{ width: 0, opacity: 0 }}
          className="border-l bg-[var(--card-bg)] overflow-hidden flex flex-col"
        >
          <div className="p-4 border-b flex items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[var(--accent)] to-violet-600 flex items-center justify-center">
                <Sparkles size={16} className="text-white" />
              </div>
              <div>
                <h3 className="text-sm font-semibold text-[var(--text-primary)]">AI Assistant</h3>
                <p className="text-xs text-[var(--text-tertiary)]">Smart document editing</p>
              </div>
            </div>
            <button
              onClick={() => setOpen(false)}
              className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] text-[var(--text-tertiary)]"
            >
              <X size={16} />
            </button>
          </div>

          <div className="flex-1 overflow-y-auto p-4 space-y-4">
            {selectedBlock ? (
              <>
                <div className="p-3 rounded-xl bg-[var(--bg-secondary)] border">
                  <p className="text-xs font-medium text-[var(--text-secondary)] mb-1">Selected Text</p>
                  <p className="text-sm text-[var(--text-primary)] line-clamp-3">
                    {selectedBlock.content?.text || 'Empty block'}
                  </p>
                </div>

                <div>
                  <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2 uppercase tracking-wider">
                    Quick Actions
                  </p>
                  <div className="grid grid-cols-2 gap-2">
                    {actions.map((action) => (
                      <button
                        key={action.id}
                        onClick={() => handleAction(action.id)}
                        disabled={aiAction.isPending}
                        className="flex flex-col items-start gap-1 p-3 rounded-xl border hover:border-[var(--accent)] hover:bg-[var(--accent)]/5 transition-all disabled:opacity-50"
                      >
                        <action.icon
                          size={16}
                          className={activeAction === action.id ? 'text-[var(--accent)] animate-pulse' : 'text-[var(--accent)]'}
                        />
                        <span className="text-sm font-medium text-[var(--text-primary)]">{action.label}</span>
                        <span className="text-xs text-[var(--text-tertiary)]">{action.desc}</span>
                      </button>
                    ))}
                  </div>
                </div>

                <div>
                  <button
                    onClick={() => setShowTones(!showTones)}
                    className="flex items-center justify-between w-full p-2 rounded-lg hover:bg-[var(--bg-tertiary)] transition-colors"
                  >
                    <span className="text-xs font-semibold text-[var(--text-secondary)] uppercase tracking-wider">
                      Tone {activeTone ? `· ${activeTone}` : ''}
                    </span>
                    <ChevronDown size={14} className={`transition-transform ${showTones ? 'rotate-180' : ''}`} />
                  </button>
                  <AnimatePresence>
                    {showTones && (
                      <motion.div
                        initial={{ height: 0, opacity: 0 }}
                        animate={{ height: 'auto', opacity: 1 }}
                        exit={{ height: 0, opacity: 0 }}
                        className="flex flex-wrap gap-1.5 mt-2"
                      >
                        {tones.map((tone) => (
                          <button
                            key={tone.id}
                            onClick={() => setActiveTone(activeTone === tone.id ? null : tone.id)}
                            className={`px-3 py-1.5 rounded-full text-xs font-medium transition-all ${
                              activeTone === tone.id
                                ? 'bg-[var(--accent)] text-white'
                                : 'bg-[var(--bg-tertiary)] text-[var(--text-secondary)] hover:bg-[var(--border)]'
                            }`}
                          >
                            {tone.label}
                          </button>
                        ))}
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>

                <div>
                  <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2 uppercase tracking-wider">
                    Custom Prompt
                  </p>
                  <textarea
                    value={customPrompt}
                    onChange={(e) => setCustomPrompt(e.target.value)}
                    placeholder="Tell AI what you want to do..."
                    className="input-field text-sm resize-none h-20"
                  />
                </div>
              </>
            ) : (
              <div className="text-center py-8">
                <div className="w-12 h-12 rounded-2xl bg-[var(--bg-tertiary)] flex items-center justify-center mx-auto mb-3">
                  <MessageSquare size={22} className="text-[var(--text-tertiary)]" />
                </div>
                <p className="text-sm font-medium text-[var(--text-primary)] mb-1">No block selected</p>
                <p className="text-xs text-[var(--text-tertiary)]">
                  Click or double-click on any text block in the document to start editing with AI
                </p>
              </div>
            )}

            <div className="pt-2 border-t space-y-2">
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                onClick={handleSuggest}
                isLoading={aiSuggestions.isPending}
              >
                <Sparkles size={14} />
                Suggest Improvements
              </Button>
              <Button
                variant="secondary"
                size="sm"
                className="w-full"
                onClick={handleAutoFill}
                isLoading={aiAutoFill.isPending}
              >
                <Wand2 size={14} />
                Auto-Fill Placeholders
              </Button>
            </div>

            {aiSuggestions.data?.suggestions && aiSuggestions.data.suggestions.length > 0 && (
              <div>
                <p className="text-xs font-semibold text-[var(--text-secondary)] mb-2 uppercase tracking-wider">
                  Suggestions
                </p>
                <div className="space-y-2">
                  {aiSuggestions.data.suggestions.slice(0, 5).map((s, i) => (
                    <div key={i} className="p-3 rounded-xl bg-amber-50 dark:bg-amber-900/10 border border-amber-200 dark:border-amber-800">
                      <p className="text-xs font-medium text-amber-800 dark:text-amber-200 mb-1">{s.suggestion_type}</p>
                      <p className="text-xs text-amber-700 dark:text-amber-300">{s.message}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  )
}
