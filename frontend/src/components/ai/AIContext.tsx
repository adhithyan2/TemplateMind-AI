import { createContext, useContext, useState, type ReactNode } from 'react'
import type { DocumentBlock } from '@/types'

interface AIContextType {
  selectedAITarget: DocumentBlock | null
  setSelectedBlock: (block: DocumentBlock | null) => void
  isAIPanelOpen: boolean
  setAIPanelOpen: (open: boolean) => void
}

const AIContext = createContext<AIContextType | undefined>(undefined)

export function AIProvider({ children }: { children: ReactNode }) {
  const [selectedAITarget, setSelectedBlock] = useState<DocumentBlock | null>(null)
  const [isAIPanelOpen, setAIPanelOpen] = useState(false)

  return (
    <AIContext.Provider value={{ selectedAITarget, setSelectedBlock, isAIPanelOpen, setAIPanelOpen }}>
      {children}
    </AIContext.Provider>
  )
}

export function useAI() {
  const context = useContext(AIContext)
  if (!context) throw new Error('useAI must be used within AIProvider')
  return context
}
