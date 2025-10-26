'use client'

import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { useState } from 'react'

interface FilterOption {
  label: string
  value: string
}

const categoryFilters: FilterOption[] = [
  { label: 'All', value: 'all' },
  { label: 'Arbitrage', value: 'arbitrage' },
  { label: 'Momentum', value: 'momentum' },
  { label: 'Mean Reversion', value: 'mean-reversion' },
  { label: 'ML', value: 'machine-learning' },
  { label: 'Market Making', value: 'market-making' },
]

const statusFilters: FilterOption[] = [
  { label: 'All Status', value: 'all' },
  { label: 'Active', value: 'active' },
  { label: 'Testing', value: 'testing' },
  { label: 'Archived', value: 'archived' },
]

interface StrategyFiltersProps {
  onCategoryChange: (category: string) => void
  onStatusChange: (status: string) => void
  currentCategory: string
  currentStatus: string
}

export function StrategyFilters({
  onCategoryChange,
  onStatusChange,
  currentCategory,
  currentStatus,
}: StrategyFiltersProps) {
  return (
    <div className="space-y-4">
      {/* Category Filters */}
      <div>
        <label className="text-sm font-medium text-gray-400 mb-2 block">
          Category
        </label>
        <div className="flex flex-wrap gap-2">
          {categoryFilters.map((filter) => (
            <Button
              key={filter.value}
              onClick={() => onCategoryChange(filter.value)}
              variant={currentCategory === filter.value ? 'default' : 'outline'}
              size="sm"
            >
              {filter.label}
            </Button>
          ))}
        </div>
      </div>

      {/* Status Filters */}
      <div>
        <label className="text-sm font-medium text-gray-400 mb-2 block">
          Status
        </label>
        <div className="flex flex-wrap gap-2">
          {statusFilters.map((filter) => (
            <Badge
              key={filter.value}
              onClick={() => onStatusChange(filter.value)}
              variant={currentStatus === filter.value ? 'default' : 'secondary'}
              className="cursor-pointer hover:opacity-80"
            >
              {filter.label}
            </Badge>
          ))}
        </div>
      </div>
    </div>
  )
}

