'use client'

import Link from 'next/link'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { TrendingUp, BarChart3, Zap, Brain } from 'lucide-react'

export interface Strategy {
  id: string
  name: string
  category: string
  description: string
  sharpeRatio: number
  return: number
  status: 'active' | 'testing' | 'archived'
}

const categories = {
  'arbitrage': { icon: Zap, color: 'bg-purple-500' },
  'momentum': { icon: TrendingUp, color: 'bg-blue-500' },
  'mean-reversion': { icon: BarChart3, color: 'bg-green-500' },
  'machine-learning': { icon: Brain, color: 'bg-orange-500' },
}

export function StrategyGrid({ strategies }: { strategies: Strategy[] }) {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
      {strategies.map((strategy) => {
        const category = categories[strategy.category as keyof typeof categories]
        const Icon = category?.icon || TrendingUp
        const bgColor = category?.color || 'bg-gray-500'
        
        return (
          <Link key={strategy.id} href={`/strategies/${strategy.id}`}>
            <Card className="border-zinc-800 bg-gradient-to-br from-zinc-900 to-zinc-950 hover:border-zinc-700 hover:shadow-lg transition-all group cursor-pointer">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex items-center space-x-2">
                    <div className={`${bgColor} p-2 rounded-lg`}>
                      <Icon className="h-5 w-5 text-white" />
                    </div>
                    <div>
                      <CardTitle className="text-lg">{strategy.name}</CardTitle>
                      <p className="text-sm text-gray-400 mt-1">{strategy.category}</p>
                    </div>
                  </div>
                  <Badge 
                    variant={strategy.status === 'active' ? 'default' : 'secondary'}
                    className="group-hover:scale-105 transition-transform"
                  >
                    {strategy.status}
                  </Badge>
                </div>
              </CardHeader>
              <CardContent>
                <p className="text-sm text-gray-300 mb-4 line-clamp-2">{strategy.description}</p>
                <div className="flex items-center justify-between text-sm">
                  <div>
                    <p className="text-gray-400">Sharpe Ratio</p>
                    <p className="text-green-500 font-bold">{strategy.sharpeRatio}</p>
                  </div>
                  <div>
                    <p className="text-gray-400">Return</p>
                    <p className="text-blue-500 font-bold">{strategy.return}%</p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </Link>
        )
      })}
    </div>
  )
}

