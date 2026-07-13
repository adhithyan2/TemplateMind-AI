import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { editorApi } from '@/services/api'
import { useEditorStore } from '@/store/editorStore'
import toast from 'react-hot-toast'

export function useDocumentBlocks(documentId: string | undefined) {
  const setBlocks = useEditorStore((s) => s.setBlocks)
  return useQuery({
    queryKey: ['blocks', documentId],
    queryFn: async () => {
      const { data } = await editorApi.getBlocks(documentId!)
      setBlocks(data)
      return data
    },
    enabled: !!documentId,
  })
}

export function useUpdateBlock() {
  const updateBlock = useEditorStore((s) => s.updateBlock)
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({
      blockId,
      data,
    }: {
      blockId: string
      data: Partial<Record<string, unknown>>
    }) => editorApi.updateBlock(blockId, data).then((r) => r.data),
    onSuccess: (data) => {
      updateBlock(data.id, data)
      queryClient.invalidateQueries({ queryKey: ['blocks'] })
    },
  })
}

export function useDeleteBlock() {
  const removeBlock = useEditorStore((s) => s.removeBlock)
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (blockId: string) => editorApi.deleteBlock(blockId),
    onSuccess: (_, blockId) => {
      removeBlock(blockId)
      queryClient.invalidateQueries({ queryKey: ['blocks'] })
      toast.success('Block deleted')
    },
    onError: () => toast.error('Failed to delete block'),
  })
}
