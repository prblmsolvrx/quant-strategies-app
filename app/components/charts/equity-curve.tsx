'use client'

import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'

interface EquityCurveProps {
  data: Array<{ index: number; equity: number }>
}

export function EquityCurve({ data }: EquityCurveProps) {
  const gradientColors = {
    from: '#3b82f6',
    to: '#8b5cf6',
  }

  return (
    <Card className="border-zinc-800 bg-gradient-to-br from-zinc-900 to-zinc-950">
      <CardHeader>
        <CardTitle>Equity Curve</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="w-full h-80">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={data}>
              <defs>
                <linearGradient id="colorEquity" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor={gradientColors.from} stopOpacity={0.8}/>
                  <stop offset="95%" stopColor={gradientColors.to} stopOpacity={0}/>
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
              <XAxis 
                dataKey="index"
                stroke="#6b7280"
                tick={{ fill: '#9ca3af' }}
              />
              <YAxis 
                stroke="#6b7280"
                tick={{ fill: '#9ca3af' }}
              />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#18181b', 
                  border: '1px solid #27272a',
                  borderRadius: '8px',
                  color: '#ffffff'
                }}
              />
              <Area 
                type="monotone" 
                dataKey="equity" 
                stroke={gradientColors.from}
                fillOpacity={1}
                fill="url(#colorEquity)"
              />
            </AreaChart>
          </ResponsiveContainer>
        </div>
      </CardContent>
    </Card>
  )
}

