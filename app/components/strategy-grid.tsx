'use client'

import Link from 'next/link'
import { Card, CardContent } from '@/components/ui/card'
import { TrendingUp, BarChart3, Zap, Brain, ArrowUpRight, CheckCircle2 } from 'lucide-react'

export interface Strategy {
  id: string
  name: string
  category: string
  description: string
  sharpeRatio: number
  return: number
  status: 'active' | 'testing' | 'archived'
  maxDrawdown?: number
  winRate?: number
}

const categoryIcons = {
  'arbitrage': { icon: Zap, color: 'bg-purple-100 text-purple-600' },
  'momentum': { icon: TrendingUp, color: 'bg-blue-100 text-blue-600' },
  'mean-reversion': { icon: BarChart3, color: 'bg-green-100 text-green-600' },
  'statistical-arbitrage': { icon: BarChart3, color: 'bg-indigo-100 text-indigo-600' },
  'machine-learning': { icon: Brain, color: 'bg-orange-100 text-orange-600' },
  'market-making': { icon: Zap, color: 'bg-cyan-100 text-cyan-600' },
  'crypto': { icon: Zap, color: 'bg-yellow-100 text-yellow-600' },
  'event-driven': { icon: Zap, color: 'bg-red-100 text-red-600' },
  'options': { icon: TrendingUp, color: 'bg-pink-100 text-pink-600' },
}

export function StrategyGrid({ strategies }: { strategies: Strategy[] }) {
  return (
    <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
      {strategies.map((strategy) => {
        const category = categoryIcons[strategy.category as keyof typeof categoryIcons]
        const Icon = category?.icon || TrendingUp
        const colorClasses = category?.color || 'bg-gray-100 text-gray-600'
        
        return (
          <Link key={strategy.id} href={`/strategies/${strategy.id}`}>
            <div className="bg-white border border-gray-200 rounded-xl p-6 hover:shadow-2xl hover:border-gray-300 transition-all duration-300 group cursor-pointer h-full">
              {/* Header */}
              <div className="flex items-start justify-between mb-4">
                <div className={`w-12 h-12 ${colorClasses} rounded-lg flex items-center justify-center flex-shrink-0`}>
                  <Icon className="w-6 h-6" />
                </div>
                <div className="flex items-center gap-2">
                  {strategy.status === 'active' && (
                    <CheckCircle2 className="w-5 h-5 text-green-600" />
                  )}
                  <ArrowUpRight className="w-5 h-5 text-gray-400 group-hover:text-gray-900 transition-colors" />
                </div>
              </div>
              
              {/* Title & Description */}
              <h3 className="text-lg font-bold text-gray-900 mb-2 group-hover:text-blue-600 transition-colors">
                {strategy.name}
              </h3>
              <p className="text-sm text-gray-600 mb-4 line-clamp-2">{strategy.description}</p>
              
              {/* Stats Grid */}
              <div className="grid grid-cols-2 gap-4 pt-4 border-t border-gray-100">
                <div>
                  <div className="text-xs text-gray-500 mb-1">Sharpe Ratio</div>
                  <div className="text-lg font-bold text-green-600">{strategy.sharpeRatio}</div>
                </div>
                <div>
                  <div className="text-xs text-gray-500 mb-1">Return</div>
                  <div className="text-lg font-bold text-blue-600">{strategy.return}%</div>
                </div>
                {strategy.winRate && (
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Win Rate</div>
                    <div className="text-lg font-bold text-purple-600">{strategy.winRate}%</div>
                  </div>
                )}
                {strategy.maxDrawdown && (
                  <div>
                    <div className="text-xs text-gray-500 mb-1">Max DD</div>
                    <div className="text-lg font-bold text-red-600">{strategy.maxDrawdown}%</div>
                  </div>
                )}
              </div>
            </div>
          </Link>
        )
      })}
    </div>
  )
}

