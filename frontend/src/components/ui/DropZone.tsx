import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { motion } from 'framer-motion'
import { Upload, FileText } from 'lucide-react'
import { clsx } from 'clsx'

interface DropZoneProps {
  onDrop: (files: File[]) => void
  isUploading?: boolean
  className?: string
}

export function DropZone({ onDrop, isUploading, className }: DropZoneProps) {
  const handleDrop = useCallback((acceptedFiles: File[]) => {
    onDrop(acceptedFiles)
  }, [onDrop])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop: handleDrop,
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
    disabled: isUploading,
  })

  return (
    <div
      {...getRootProps()}
      className={clsx(
        'relative cursor-pointer rounded-2xl border-2 border-dashed transition-all duration-200',
        isDragActive
          ? 'border-[var(--accent)] bg-[var(--accent)]/5'
          : 'border-[var(--border)] hover:border-[var(--accent)] hover:bg-[var(--bg-secondary)]',
        isUploading && 'opacity-50 cursor-not-allowed',
        className
      )}
    >
      <input {...getInputProps()} />
      <motion.div
        className="flex flex-col items-center justify-center py-12 px-6 text-center"
        animate={isDragActive ? { scale: 1.02 } : { scale: 1 }}
      >
        <div className={clsx(
          'w-16 h-16 rounded-2xl flex items-center justify-center mb-4 transition-colors',
          isDragActive ? 'bg-[var(--accent)]/20 text-[var(--accent)]' : 'bg-[var(--bg-tertiary)] text-[var(--text-tertiary)]'
        )}>
          {isUploading ? (
            <svg className="animate-spin h-8 w-8" viewBox="0 0 24 24">
              <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
              <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
            </svg>
          ) : (
            isDragActive ? <Upload size={32} /> : <FileText size={32} />
          )}
        </div>
        <p className="text-lg font-medium text-[var(--text-primary)] mb-1">
          {isDragActive ? 'Drop your PDF here' : 'Upload PDF Template'}
        </p>
        <p className="text-sm text-[var(--text-tertiary)] max-w-sm">
          Drag and drop your editable PDF here, or click to browse. Maximum file size: 10MB
        </p>
      </motion.div>
    </div>
  )
}
