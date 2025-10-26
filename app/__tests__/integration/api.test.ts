import { describe, it, expect, beforeAll, afterAll } from '@jest/globals'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:3000/api'

describe('API Integration Tests', () => {
  beforeAll(() => {
    // Setup
  })

  afterAll(() => {
    // Cleanup
  })

  describe('Strategies API', () => {
    it('should fetch all strategies', async () => {
      const response = await axios.get(`${API_URL}/strategies`)
      expect(response.status).toBe(200)
      expect(Array.isArray(response.data)).toBe(true)
    })

    it('should fetch strategy by ID', async () => {
      const response = await axios.get(`${API_URL}/strategies/cointegration-pairs`)
      expect(response.status).toBe(200)
      expect(response.data).toHaveProperty('id')
      expect(response.data).toHaveProperty('name')
    })

    it('should filter strategies by category', async () => {
      const response = await axios.get(`${API_URL}/strategies?category=momentum`)
      expect(response.status).toBe(200)
      expect(Array.isArray(response.data)).toBe(true)
    })
  })

  describe('Backtesting API', () => {
    it('should run a backtest', async () => {
      const response = await axios.post(`${API_URL}/backtest`, {
        strategy_id: 'cointegration-pairs',
        start_date: '2020-01-01',
        end_date: '2024-01-01',
        initial_capital: 100000,
      })
      
      expect(response.status).toBe(200)
      expect(response.data).toHaveProperty('total_return')
      expect(response.data).toHaveProperty('sharpe_ratio')
    })
  })

  describe('Performance API', () => {
    it('should fetch performance metrics', async () => {
      const response = await axios.get(`${API_URL}/performance`)
      expect(response.status).toBe(200)
      expect(response.data).toHaveProperty('total_strategies')
      expect(response.data).toHaveProperty('active_strategies')
    })
  })
})

