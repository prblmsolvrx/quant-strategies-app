'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { TrendingUp, TrendingDown, DollarSign, Activity } from 'lucide-react'

const stats = [
  {
    title: 'Total Strategies',
    value: '181',
    change: '+12%',
    trend: 'up',
    icon: Activity,
    description: 'Active strategies'
  },
  {
    title: 'Portfolio Value',
    value: '$1,245,000',
    change: '+8.5%',
    trend: 'up',
    icon: DollarSign,
    description: 'Current value'
  },
  {
    title: 'Sharpe Ratio',
    value: '1.85',
    change: '+0.23',
    trend: 'up',
    icon: TrendingUp,
    description: 'Risk-adjusted returns'
  },
  {
    title: 'Max Drawdown',
    value: '5.2%',
    change: '-1.8%',
    trend: 'down',
    icon: TrendingDown,
    description: 'Peak to trough'
  }
]

export function StatsCards() {
  return (
    <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
      {stats.map((stat) => (
        <Card key={stat.title} className="border-zinc-800 bg-gradient-to-br from-zinc-900 to-zinc-950 hover:border-zinc-700 transition-all">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-gray-400">
              {stat.title}
            </CardTitle>
            <stat.icon className="h-4 w-4 text-gray-600" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-white">{stat.value}</div>
            <p className="text-xs flex items-center mt-1">
              <span className={stat.trend === 'up' ? 'text-green-500' : 'text-red-500'}>
                {stat.change}
              </span>
              <span className="text-gray-400 ml-2">{stat.description}</span>
            </p>
          </CardContent>
        </Card>
      ))}
    </div>
  )
}

