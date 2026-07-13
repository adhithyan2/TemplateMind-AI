import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { documentApi } from '@/services/api'
import toast from 'react-hot-toast'

export function useDocuments(params?: { page?: number; page_size?: number }) {
  return useQuery({
    queryKey: ['documents', params],
    queryFn: () => documentApi.list(params).then((r) => r.data),
  })
}

export function useDocument(id: string | undefined) {
  return useQuery({
    queryKey: ['document', id],
    queryFn: () => documentApi.get(id!).then((r) => r.data),
    enabled: !!id,
  })
}

export function useUploadDocument() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: ({ file, title }: { file: File; title?: string }) =>
      documentApi.upload(file, title).then((r) => r.data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] })
      toast.success('Document uploaded successfully')
    },
    onError: (error: any) => {
      toast.error(error?.response?.data?.detail || 'Upload failed')
    },
  })
}

export function useDeleteDocument() {
  const queryClient = useQueryClient()
  return useMutation({
    mutationFn: (id: string) => documentApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] })
      toast.success('Document deleted')
    },
    onError: () => toast.error('Delete failed'),
  })
}
