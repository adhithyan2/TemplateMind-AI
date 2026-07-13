import { create } from 'zustand'
import type { DocumentBlock } from '@/types'

interface HistoryEntry {
  blocks: DocumentBlock[]
  description: string
}

interface EditorState {
  documentId: string | null
  blocks: DocumentBlock[]
  selectedBlockId: string | null
  isAiAssistantOpen: boolean
  zoom: number
  history: HistoryEntry[]
  historyIndex: number
  setDocumentId: (id: string | null) => void
  setBlocks: (blocks: DocumentBlock[]) => void
  updateBlock: (blockId: string, data: Partial<DocumentBlock>) => void
  addBlock: (block: DocumentBlock) => void
  removeBlock: (blockId: string) => void
  selectBlock: (blockId: string | null) => void
  setAiAssistantOpen: (open: boolean) => void
  setZoom: (zoom: number) => void
  undo: () => void
  redo: () => void
  pushHistory: (description?: string) => void
}

export const useEditorStore = create<EditorState>((set, get) => ({
  documentId: null,
  blocks: [],
  selectedBlockId: null,
  isAiAssistantOpen: false,
  zoom: 100,
  history: [],
  historyIndex: -1,

  setDocumentId: (id) => set({ documentId: id }),

  setBlocks: (blocks) => set({ blocks, history: [{ blocks: [...blocks], description: 'Initial load' }], historyIndex: 0 }),

  updateBlock: (blockId, data) =>
    set((state) => ({
      blocks: state.blocks.map((b) =>
        b.id === blockId ? { ...b, ...data } : b
      ),
    })),

  addBlock: (block) =>
    set((state) => ({ blocks: [...state.blocks, block] })),

  removeBlock: (blockId) =>
    set((state) => ({
      blocks: state.blocks.filter((b) => b.id !== blockId),
    })),

  selectBlock: (blockId) => set({ selectedBlockId: blockId }),

  setAiAssistantOpen: (open) => set({ isAiAssistantOpen: open }),

  setZoom: (zoom) => set({ zoom: Math.max(25, Math.min(200, zoom)) }),

  pushHistory: (description = 'Edit') => {
    const state = get()
    const entry: HistoryEntry = { blocks: JSON.parse(JSON.stringify(state.blocks)), description }
    const newHistory = state.history.slice(0, state.historyIndex + 1)
    newHistory.push(entry)
    if (newHistory.length > 50) newHistory.shift()
    set({ history: newHistory, historyIndex: newHistory.length - 1 })
  },

  undo: () => {
    const state = get()
    if (state.historyIndex <= 0) return
    const newIndex = state.historyIndex - 1
    const entry = state.history[newIndex]
    if (entry) {
      set({ blocks: JSON.parse(JSON.stringify(entry.blocks)), historyIndex: newIndex })
    }
  },

  redo: () => {
    const state = get()
    if (state.historyIndex >= state.history.length - 1) return
    const newIndex = state.historyIndex + 1
    const entry = state.history[newIndex]
    if (entry) {
      set({ blocks: JSON.parse(JSON.stringify(entry.blocks)), historyIndex: newIndex })
    }
  },
}))
