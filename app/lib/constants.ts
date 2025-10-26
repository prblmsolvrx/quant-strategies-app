// App-wide constants

export const APP_NAME = 'Quant Strategies'
export const APP_DESCRIPTION = 'Ultimate Algorithmic Trading Platform with 181+ Strategies'

export const API_ENDPOINTS = {
  STRATEGIES: '/api/strategies',
  BACKTEST: '/api/backtest',
  PERFORMANCE: '/api/performance',
  CATEGORIES: '/api/categories',
  LOGS: '/api/logs',
} as const

export const STRATEGY_CATEGORIES = [
  'arbitrage',
  'momentum',
  'mean-reversion',
  'machine-learning',
  'market-making',
  'statistical-arbitrage',
  'crypto',
  'event-driven',
  'options',
] as const

export const DEFAULT_BACKTEST_PARAMS = {
  startDate: '2020-01-01',
  endDate: '2024-01-01',
  initialCapital: 100000,
  commission: 0.001,
} as const

export const PERFORMANCE_METRICS = {
  SHARPE_RATIO: 'sharpe_ratio',
  TOTAL_RETURN: 'total_return',
  MAX_DRAWDOWN: 'max_drawdown',
  WIN_RATE: 'win_rate',
  VOLATILITY: 'volatility',
} as const

export const STATUS_COLORS = {
  active: 'bg-green-500',
  testing: 'bg-yellow-500',
  archived: 'bg-gray-500',
  error: 'bg-red-500',
} as const

