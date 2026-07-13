import { clsx } from 'clsx'
import type { ReactNode } from 'react'

interface BadgeProps {
  variant?: 'default' | 'primary' | 'success' | 'warning' | 'error'
  children: ReactNode
  className?: string
}

export function Badge({ variant = 'default', children, className }: BadgeProps) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
        {
          'bg-[var(--bg-tertiary)] text-[var(--text-secondary)]': variant === 'default',
          'bg-primary-100 text-primary-700 dark:bg-primary-900/30 dark:text-primary-300': variant === 'primary',
          'bg-emerald-100 text-emerald-700 dark:bg-emerald-900/30 dark:text-emerald-300': variant === 'success',
          'bg-amber-100 text-amber-700 dark:bg-amber-900/30 dark:text-amber-300': variant === 'warning',
          'bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-300': variant === 'error',
        },
        className
      )}
    >
      {children}
    </span>
  )
}
