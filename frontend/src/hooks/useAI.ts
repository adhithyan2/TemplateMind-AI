import { useMutation } from '@tanstack/react-query'
import { aiApi } from '@/services/api'
import { useEditorStore } from '@/store/editorStore'
import toast from 'react-hot-toast'

export function useAIAction() {
  const updateBlock = useEditorStore((s) => s.updateBlock)
  return useMutation({
    mutationFn: (data: {
      document_id: string
      block_id: string
      action_type: string
      tone?: string
      custom_prompt?: string
    }) => aiApi.action(data).then((r) => r.data),
    onSuccess: (data) => {
      updateBlock(data.block_id, { content: data.modified_content })
      toast.success('AI action completed')
    },
    onError: () => toast.error('AI processing failed'),
  })
}

export function useAISuggestions() {
  return useMutation({
    mutationFn: (data: { document_id: string; block_ids?: string[] }) =>
      aiApi.suggestImprovements(data).then((r) => r.data),
  })
}

export function useAIAutoFill() {
  return useMutation({
    mutationFn: (document_id: string) => aiApi.autoFill(document_id),
    onSuccess: () => toast.success('Fields auto-filled'),
    onError: () => toast.error('Auto-fill failed'),
  })
}

export function useAIGenerateSection() {
  return useMutation({
    mutationFn: (data: {
      document_id: string
      section_title: string
      context?: string
    }) => aiApi.generateSection(data).then((r) => r.data),
    onSuccess: () => toast.success('Section generated'),
    onError: () => toast.error('Generation failed'),
  })
}
