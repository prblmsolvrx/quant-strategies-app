'use client'

import { useWebSocket } from '@/components/live/websocket-provider'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Activity, Wifi, WifiOff } from 'lucide-react'
import { Badge } from '@/components/ui/badge'

export function LiveIndicators() {
  const { connected, error } = useWebSocket()

  return (
    <div className="flex items-center gap-4 mb-4">
      <Card className="border-zinc-800 bg-gradient-to-br from-zinc-900 to-zinc-950">
        <CardContent className="p-4">
          <div className="flex items-center gap-2">
            {connected ? (
              <>
                <Wifi className="h-4 w-4 text-green-500" />
                <span className="text-sm text-green-500">Connected</span>
              </>
            ) : (
              <>
                <WifiOff className="h-4 w-4 text-red-500" />
                <span className="text-sm text-red-500">Disconnected</span>
              </>
            )}
          </div>
        </CardContent>
      </Card>
      
      <Badge className={connected ? 'bg-green-500' : 'bg-gray-500'}>
        <Activity className="h-3 w-3 mr-1" />
        {connected ? 'LIVE' : 'OFFLINE'}
      </Badge>

      {error && (
        <Card className="border-red-500 bg-red-950/20">
          <CardContent className="p-4">
            <p className="text-sm text-red-400">{error}</p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}

