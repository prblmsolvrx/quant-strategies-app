'use client'

import { cn } from '@/lib/utils'

interface PulseProps {
  className?: string
  size?: 'sm' | 'md' | 'lg'
}

export function Pulse({ className, size = 'md' }: PulseProps) {
  const sizeClasses = {
    sm: 'h-2 w-2',
    md: 'h-3 w-3',
    lg: 'h-4 w-4',
  }

  return (
    <span
      className={cn(
        'inline-flex rounded-full bg-green-500 animate-pulse',
        sizeClasses[size],
        className
      )}
    />
  )
}

