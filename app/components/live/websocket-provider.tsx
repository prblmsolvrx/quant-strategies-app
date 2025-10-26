'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'

interface WebSocketContextType {
  connected: boolean
  price: number | null
  positions: any[]
  error: string | null
}

const WebSocketContext = createContext<WebSocketContextType>({
  connected: false,
  price: null,
  positions: [],
  error: null,
})

export function WebSocketProvider({ children }: { children: ReactNode }) {
  const [connected, setConnected] = useState(false)
  const [price, setPrice] = useState<number | null>(null)
  const [positions, setPositions] = useState<any[]>([])
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    // In production, connect to actual WebSocket server
    const ws = new WebSocket('ws://localhost:8001')

    ws.onopen = () => {
      setConnected(true)
      setError(null)
    }

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      
      if (data.type === 'price') {
        setPrice(data.price)
      } else if (data.type === 'positions') {
        setPositions(data.positions)
      }
    }

    ws.onerror = () => {
      setError('WebSocket connection error')
      setConnected(false)
    }

    ws.onclose = () => {
      setConnected(false)
      // Attempt to reconnect
      setTimeout(() => {
        // Reconnect logic
      }, 5000)
    }

    return () => {
      ws.close()
    }
  }, [])

  return (
    <WebSocketContext.Provider value={{ connected, price, positions, error }}>
      {children}
    </WebSocketContext.Provider>
  )
}

export function useWebSocket() {
  return useContext(WebSocketContext)
}

