import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface Strategy {
  id: string
  name: string
  category: string
  description: string
  sharpe_ratio: number
  return_percentage: number
  status: string
}

export interface StrategyDetail extends Strategy {
  parameters: Record<string, any>
  performance_metrics: Record<string, number>
  backtest_results?: any
}

export const strategiesApi = {
  // Get all strategies
  getAll: async (category?: string, status?: string): Promise<Strategy[]> => {
    const params = new URLSearchParams()
    if (category) params.append('category', category)
    if (status) params.append('status', status)
    
    const { data } = await api.get(`/api/strategies?${params.toString()}`)
    return data
  },

  // Get strategy by ID
  getById: async (id: string): Promise<StrategyDetail> => {
    const { data } = await api.get(`/api/strategies/${id}`)
    return data
  },

  // Run backtest
  runBacktest: async (params: {
    strategy_id: string
    start_date: string
    end_date: string
    initial_capital: number
    commission?: number
  }) => {
    const { data } = await api.post('/api/backtest', params)
    return data
  },

  // Get performance metrics
  getPerformance: async () => {
    const { data } = await api.get('/api/performance')
    return data
  },

  // Get categories
  getCategories: async () => {
    const { data } = await api.get('/api/categories')
    return data
  },
}

export default api

