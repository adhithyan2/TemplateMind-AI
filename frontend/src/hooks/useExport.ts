import { useMutation, useQuery } from '@tanstack/react-query'
import { exportApi } from '@/services/api'
import toast from 'react-hot-toast'

export function useExportPDF() {
  return useMutation({
    mutationFn: (document_id: string) => exportApi.exportPDF(document_id).then((r) => r.data),
    onSuccess: (data) => {
      toast.success('PDF generated successfully')
      exportApi.download(data.id).then((r) => {
        const url = window.URL.createObjectURL(new Blob([r.data]))
        const link = document.createElement('a')
        link.href = url
        link.download = `document-${data.id.slice(0, 8)}.pdf`
        link.click()
        window.URL.revokeObjectURL(url)
      })
    },
    onError: () => toast.error('PDF export failed'),
  })
}

export function useExportHistory() {
  return useQuery({
    queryKey: ['export-history'],
    queryFn: () => exportApi.history().then((r) => r.data),
  })
}
