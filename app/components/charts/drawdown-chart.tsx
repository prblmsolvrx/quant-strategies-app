'use client'

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface DrawdownChartProps {
  data: Array<{ period: string; drawdown: number }>
}

export function DrawdownChart({ data }: DrawdownChartProps) {
  return (
    <Card className="border-zinc-800 bg-gradient-to-br from-zinc-900 to-zinc-950">
      <CardHeader>
        <CardTitle>Drawdown Analysis</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="w-full h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data}>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis 
                dataKey="period"
                stroke="#6b7280"
                tick={{ fill: '#9ca3af' }}
              />
              <YAxis 
                stroke="#6b7280"
                tick={{ fill: '#9ca3af' }}
                label={{ value: 'Drawdown (%)', angle: -90, position: 'insideLeft', fill: '#9ca3af' }}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#18181b', 
                  border: '1px solid #27272a',
                  borderRadius: '8px',
                  color: '#ffffff'
                }}
              />
              <Bar dataKey="drawdown">
                {data.map((entry, index) => (
                  <Cell 
                    key={`cell-${index}`} 
                    fill={entry.drawdown < 0 ? '#ef4444' : '#10b981'} 
                  />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  )
}

