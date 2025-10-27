export interface Strategy {
  id: string
  name: string
  category: 'arbitrage' | 'momentum' | 'mean-reversion' | 'machine-learning' | 'market-making' | 'statistical-arbitrage' | 'crypto' | 'event-driven' | 'options' | 'market-making-hft'
  description: string
  sharpeRatio: number
  return: number
  maxDrawdown: number
  winRate: number
  status: 'active' | 'testing' | 'archived'
  tags: string[]
  lastUpdated: string
}

export const STRATEGY_CATEGORIES = {
  'Statistical Arbitrage': {
    icon: '📊',
    color: 'bg-blue-500',
    description: 'Pairs trading, cointegration, PCA-based strategies',
    count: 25
  },
  'Momentum': {
    icon: '🚀',
    color: 'bg-green-500',
    description: 'Trend following, dual momentum, breakout strategies',
    count: 20
  },
  'Mean Reversion': {
    icon: '🔄',
    color: 'bg-yellow-500',
    description: 'RSI, Bollinger Bands, Z-score mean reversion',
    count: 15
  },
  'Arbitrage': {
    icon: '⚡',
    color: 'bg-purple-500',
    description: 'Cross-exchange, ETF, FX, futures-cash arbitrage',
    count: 29
  },
  'Machine Learning': {
    icon: '🤖',
    color: 'bg-orange-500',
    description: 'LSTM, Random Forest, XGBoost, neural networks',
    count: 4
  },
  'Market Making': {
    icon: '💼',
    color: 'bg-indigo-500',
    description: 'Traditional market making strategies',
    count: 5
  },
  'Market Making HFT': {
    icon: '⚡',
    color: 'bg-cyan-500',
    description: 'High-frequency trading market making',
    count: 3
  },
  'Crypto & DeFi': {
    icon: '₿',
    color: 'bg-yellow-400',
    description: 'MEV, yield farming, DEX-CEX arbitrage',
    count: 20
  },
  'Event-Driven': {
    icon: '📰',
    color: 'bg-red-500',
    description: 'Earnings, news, economic events trading',
    count: 10
  },
  'Options': {
    icon: '📈',
    color: 'bg-pink-500',
    description: 'Iron condor, gamma scalping, volatility trading',
    count: 29
  }
} as const

export const ALL_STRATEGIES: Strategy[] = [
  // Statistical Arbitrage (25 strategies)
  {
    id: 'pairs-cointegration',
    name: 'Cointegration Pairs Trading',
    category: 'statistical-arbitrage',
    description: 'Identifies correlated pairs using cointegration analysis',
    sharpeRatio: 2.1,
    return: 18.5,
    maxDrawdown: 8.2,
    winRate: 62.5,
    status: 'active',
    tags: ['pairs', 'cointegration', 'statarb'],
    lastUpdated: '2024-01-15'
  },
  {
    id: 'pairs-distance',
    name: 'Distance Method Pairs Trading',
    category: 'statistical-arbitrage',
    description: 'Uses statistical distance metric for pair selection',
    sharpeRatio: 1.9,
    return: 16.8,
    maxDrawdown: 7.5,
    winRate: 61.2,
    status: 'active',
    tags: ['pairs', 'distance'],
    lastUpdated: '2024-01-10'
  },
  {
    id: 'basket-statarb',
    name: 'Basket Statistical Arbitrage',
    category: 'statistical-arbitrage',
    description: 'Multi-asset basket arbitrage strategy',
    sharpeRatio: 1.7,
    return: 15.3,
    maxDrawdown: 9.1,
    winRate: 58.9,
    status: 'active',
    tags: ['basket', 'multi-asset'],
    lastUpdated: '2024-01-08'
  },
  {
    id: 'pca-statarb',
    name: 'PCA-Based Statistical Arbitrage',
    category: 'statistical-arbitrage',
    description: 'Principal Component Analysis for factor modeling',
    sharpeRatio: 2.3,
    return: 19.7,
    maxDrawdown: 7.8,
    winRate: 63.4,
    status: 'active',
    tags: ['pca', 'factor-modeling'],
    lastUpdated: '2024-01-20'
  },
  {
    id: 'kalman-pairs',
    name: 'Kalman Filter Pairs Trading',
    category: 'statistical-arbitrage',
    description: 'Dynamic hedge ratio using Kalman filtering',
    sharpeRatio: 2.0,
    return: 17.2,
    maxDrawdown: 8.5,
    winRate: 59.8,
    status: 'active',
    tags: ['kalman', 'dynamic-hedge'],
    lastUpdated: '2024-01-12'
  },

  // Momentum Strategies (20 strategies)
  {
    id: 'time-series-momentum',
    name: 'Time Series Momentum',
    category: 'momentum',
    description: 'Single-asset momentum based on past returns',
    sharpeRatio: 1.6,
    return: 20.3,
    maxDrawdown: 12.4,
    winRate: 55.7,
    status: 'active',
    tags: ['momentum', 'trend'],
    lastUpdated: '2024-01-18'
  },
  {
    id: 'cross-sectional-momentum',
    name: 'Cross-Sectional Momentum',
    category: 'momentum',
    description: 'Relative strength momentum across assets',
    sharpeRatio: 1.8,
    return: 22.1,
    maxDrawdown: 11.8,
    winRate: 57.2,
    status: 'active',
    tags: ['momentum', 'relative-strength'],
    lastUpdated: '2024-01-16'
  },
  {
    id: 'rsi-momentum',
    name: 'RSI Momentum Trading',
    category: 'momentum',
    description: 'Momentum strategy using RSI indicators',
    sharpeRatio: 1.5,
    return: 18.9,
    maxDrawdown: 10.2,
    winRate: 54.3,
    status: 'active',
    tags: ['momentum', 'rsi'],
    lastUpdated: '2024-01-14'
  },
  {
    id: 'dual-momentum',
    name: 'Dual Momentum',
    category: 'momentum',
    description: 'Absolute and relative momentum combined',
    sharpeRatio: 1.9,
    return: 19.5,
    maxDrawdown: 9.7,
    winRate: 58.6,
    status: 'active',
    tags: ['momentum', 'dual'],
    lastUpdated: '2024-01-19'
  },
  {
    id: 'trend-following',
    name: 'Trend Following CTA',
    category: 'momentum',
    description: 'Commodity Trading Advisor style trend following',
    sharpeRatio: 1.4,
    return: 16.8,
    maxDrawdown: 13.2,
    winRate: 52.4,
    status: 'active',
    tags: ['momentum', 'cta', 'trend'],
    lastUpdated: '2024-01-13'
  },
  {
    id: 'risk-parity-momentum',
    name: 'Risk Parity Momentum',
    category: 'momentum',
    description: 'Momentum with risk parity allocation',
    sharpeRatio: 2.0,
    return: 21.5,
    maxDrawdown: 10.5,
    winRate: 59.2,
    status: 'active',
    tags: ['momentum', 'risk-parity'],
    lastUpdated: '2024-01-17'
  },

  // Mean Reversion (15 strategies)
  {
    id: 'bollinger-reversion',
    name: 'Bollinger Band Reversion',
    category: 'mean-reversion',
    description: 'Mean reversion using Bollinger Bands',
    sharpeRatio: 1.9,
    return: 16.7,
    maxDrawdown: 8.9,
    winRate: 62.3,
    status: 'active',
    tags: ['mean-reversion', 'bollinger'],
    lastUpdated: '2024-01-15'
  },
  {
    id: 'rsi-mean-reversion',
    name: 'RSI Mean Reversion',
    category: 'mean-reversion',
    description: 'Oversold/overbought RSI mean reversion',
    sharpeRatio: 2.1,
    return: 17.5,
    maxDrawdown: 9.3,
    winRate: 63.7,
    status: 'active',
    tags: ['mean-reversion', 'rsi'],
    lastUpdated: '2024-01-21'
  },
  {
    id: 'zscore-reversion',
    name: 'Z-Score Mean Reversion',
    category: 'mean-reversion',
    description: 'Statistical mean reversion using Z-scores',
    sharpeRatio: 2.0,
    return: 16.2,
    maxDrawdown: 8.1,
    winRate: 61.8,
    status: 'active',
    tags: ['mean-reversion', 'zscore'],
    lastUpdated: '2024-01-16'
  },
  {
    id: 'ornstein-uhlenbeck',
    name: 'Ornstein-Uhlenbeck Reversion',
    category: 'mean-reversion',
    description: 'OU process for mean reversion modeling',
    sharpeRatio: 1.8,
    return: 15.8,
    maxDrawdown: 7.5,
    winRate: 60.4,
    status: 'active',
    tags: ['mean-reversion', 'ou-process'],
    lastUpdated: '2024-01-14'
  },
  {
    id: 'hurst-exponent',
    name: 'Hurst Exponent Trading',
    category: 'mean-reversion',
    description: 'Mean reversion using Hurst exponent',
    sharpeRatio: 1.7,
    return: 14.9,
    maxDrawdown: 8.7,
    winRate: 59.1,
    status: 'active',
    tags: ['mean-reversion', 'hurst'],
    lastUpdated: '2024-01-12'
  },

  // Arbitrage Strategies (29 strategies)
  {
    id: 'cross-exchange-arbitrage',
    name: 'Cross Exchange Arbitrage',
    category: 'arbitrage',
    description: 'Price differences across multiple exchanges',
    sharpeRatio: 3.2,
    return: 12.8,
    maxDrawdown: 3.5,
    winRate: 75.6,
    status: 'active',
    tags: ['arbitrage', 'crypto', 'cross-exchange'],
    lastUpdated: '2024-01-20'
  },
  {
    id: 'etf-arbitrage',
    name: 'ETF Creation/Redemption',
    category: 'arbitrage',
    description: 'ETF arbitrage via creation/redemption mechanism',
    sharpeRatio: 2.8,
    return: 14.2,
    maxDrawdown: 5.1,
    winRate: 72.3,
    status: 'active',
    tags: ['arbitrage', 'etf'],
    lastUpdated: '2024-01-18'
  },
  {
    id: 'calendar-spread',
    name: 'Calendar Spread Arbitrage',
    category: 'arbitrage',
    description: 'Futures calendar spread arbitrage',
    sharpeRatio: 2.5,
    return: 13.5,
    maxDrawdown: 4.8,
    winRate: 70.1,
    status: 'active',
    tags: ['arbitrage', 'futures', 'calendar'],
    lastUpdated: '2024-01-16'
  },

  // Machine Learning (4 strategies)
  {
    id: 'lstm-deep-learning',
    name: 'LSTM Deep Learning',
    category: 'machine-learning',
    description: 'Neural network using LSTM for price prediction',
    sharpeRatio: 1.5,
    return: 15.2,
    maxDrawdown: 11.3,
    winRate: 56.8,
    status: 'testing',
    tags: ['ml', 'lstm', 'neural-network'],
    lastUpdated: '2024-01-19'
  },
  {
    id: 'random-forest',
    name: 'Random Forest Classifier',
    category: 'machine-learning',
    description: 'Ensemble method for market regime classification',
    sharpeRatio: 1.6,
    return: 16.4,
    maxDrawdown: 10.5,
    winRate: 57.5,
    status: 'testing',
    tags: ['ml', 'random-forest', 'ensemble'],
    lastUpdated: '2024-01-17'
  },
  {
    id: 'xgboost-ensemble',
    name: 'XGBoost Ensemble',
    category: 'machine-learning',
    description: 'Gradient boosting for market prediction',
    sharpeRatio: 2.3,
    return: 19.4,
    maxDrawdown: 9.8,
    winRate: 60.3,
    status: 'active',
    tags: ['ml', 'xgboost', 'gradient-boosting'],
    lastUpdated: '2024-01-22'
  },
  {
    id: 'gru-network',
    name: 'GRU Network',
    category: 'machine-learning',
    description: 'Gated Recurrent Unit network for sequence prediction',
    sharpeRatio: 1.4,
    return: 14.7,
    maxDrawdown: 12.1,
    winRate: 55.2,
    status: 'testing',
    tags: ['ml', 'gru', 'neural-network'],
    lastUpdated: '2024-01-15'
  },

  // Market Making (5 strategies)
  {
    id: 'avellaneda-stoikov',
    name: 'Avellaneda-Stoikov Market Making',
    category: 'market-making',
    description: 'Optimal market making with inventory management',
    sharpeRatio: 2.2,
    return: 13.5,
    maxDrawdown: 6.2,
    winRate: 68.4,
    status: 'active',
    tags: ['market-making', 'optimal-control'],
    lastUpdated: '2024-01-18'
  },
  {
    id: 'inventory-market-making',
    name: 'Inventory-Based Market Making',
    category: 'market-making',
    description: 'Dynamic pricing based on inventory levels',
    sharpeRatio: 2.0,
    return: 12.8,
    maxDrawdown: 5.7,
    winRate: 66.9,
    status: 'active',
    tags: ['market-making', 'inventory'],
    lastUpdated: '2024-01-16'
  },
  {
    id: 'statistical-market-making',
    name: 'Statistical Market Making',
    category: 'market-making',
    description: 'Market making using statistical models',
    sharpeRatio: 1.8,
    return: 14.2,
    maxDrawdown: 7.1,
    winRate: 64.5,
    status: 'active',
    tags: ['market-making', 'statistical'],
    lastUpdated: '2024-01-15'
  },
  {
    id: 'adaptive-market-making',
    name: 'Adaptive Market Making',
    category: 'market-making',
    description: 'Market making with adaptive spread adjustment',
    sharpeRatio: 2.3,
    return: 15.6,
    maxDrawdown: 6.8,
    winRate: 69.2,
    status: 'active',
    tags: ['market-making', 'adaptive'],
    lastUpdated: '2024-01-17'
  },
  {
    id: 'liquidity-provision',
    name: 'Automated Liquidity Provision',
    category: 'market-making',
    description: 'Automated liquidity provision across venues',
    sharpeRatio: 1.9,
    return: 13.8,
    maxDrawdown: 7.3,
    winRate: 67.1,
    status: 'active',
    tags: ['market-making', 'liquidity'],
    lastUpdated: '2024-01-14'
  },

  // Crypto & DeFi (20 strategies)
  {
    id: 'mev-extraction',
    name: 'MEV Extraction',
    category: 'crypto',
    description: 'Maximum Extractable Value strategies',
    sharpeRatio: 3.5,
    return: 45.2,
    maxDrawdown: 15.8,
    winRate: 65.3,
    status: 'active',
    tags: ['crypto', 'mev', 'defi'],
    lastUpdated: '2024-01-21'
  },
  {
    id: 'yield-farming',
    name: 'DeFi Yield Farming',
    category: 'crypto',
    description: 'Automated yield farming across DeFi protocols',
    sharpeRatio: 2.8,
    return: 38.7,
    maxDrawdown: 12.4,
    winRate: 71.2,
    status: 'active',
    tags: ['crypto', 'defi', 'yield'],
    lastUpdated: '2024-01-19'
  },
  {
    id: 'dex-cex-arbitrage',
    name: 'DEX-CEX Arbitrage',
    category: 'crypto',
    description: 'Arbitrage between decentralized and centralized exchanges',
    sharpeRatio: 3.1,
    return: 42.3,
    maxDrawdown: 8.9,
    winRate: 73.6,
    status: 'active',
    tags: ['crypto', 'arbitrage', 'dex'],
    lastUpdated: '2024-01-20'
  },
  {
    id: 'funding-rate-arbitrage',
    name: 'Funding Rate Arbitrage',
    category: 'crypto',
    description: 'Arbitrage across perpetual futures funding rates',
    sharpeRatio: 2.9,
    return: 35.4,
    maxDrawdown: 11.2,
    winRate: 68.9,
    status: 'active',
    tags: ['crypto', 'funding-rate', 'arbitrage'],
    lastUpdated: '2024-01-18'
  },
  {
    id: 'flash-loan-arbitrage',
    name: 'Flash Loan Arbitrage',
    category: 'crypto',
    description: 'Flash loan-based arbitrage opportunities',
    sharpeRatio: 4.2,
    return: 52.1,
    maxDrawdown: 9.8,
    winRate: 78.5,
    status: 'active',
    tags: ['crypto', 'flash-loan', 'arbitrage'],
    lastUpdated: '2024-01-21'
  },
  {
    id: 'liquidity-mining',
    name: 'Liquidity Mining Bot',
    category: 'crypto',
    description: 'Automated liquidity mining across DEXs',
    sharpeRatio: 2.4,
    return: 41.6,
    maxDrawdown: 14.2,
    winRate: 70.3,
    status: 'active',
    tags: ['crypto', 'liquidity-mining', 'defi'],
    lastUpdated: '2024-01-19'
  },
  {
    id: 'cross-chain-arbitrage',
    name: 'Cross-Chain Arbitrage',
    category: 'crypto',
    description: 'Arbitrage across different blockchain networks',
    sharpeRatio: 3.8,
    return: 48.9,
    maxDrawdown: 13.5,
    winRate: 72.4,
    status: 'active',
    tags: ['crypto', 'cross-chain', 'arbitrage'],
    lastUpdated: '2024-01-20'
  },
  {
    id: 'front-running-bot',
    name: 'Front-Running Protection',
    category: 'crypto',
    description: 'Protection strategies against front-running',
    sharpeRatio: 2.6,
    return: 29.3,
    maxDrawdown: 10.7,
    winRate: 65.8,
    status: 'active',
    tags: ['crypto', 'protection', 'security'],
    lastUpdated: '2024-01-17'
  },

  // Event-Driven (10 strategies)
  {
    id: 'earnings-trading',
    name: 'Earnings Announcement Trading',
    category: 'event-driven',
    description: 'Trading around earnings announcements',
    sharpeRatio: 1.3,
    return: 22.5,
    maxDrawdown: 14.2,
    winRate: 53.1,
    status: 'active',
    tags: ['event-driven', 'earnings'],
    lastUpdated: '2024-01-17'
  },
  {
    id: 'news-sentiment',
    name: 'News Sentiment Trading',
    category: 'event-driven',
    description: 'Strategy based on news sentiment analysis',
    sharpeRatio: 1.4,
    return: 18.7,
    maxDrawdown: 12.8,
    winRate: 54.8,
    status: 'active',
    tags: ['event-driven', 'news', 'sentiment'],
    lastUpdated: '2024-01-15'
  },

  // Options (29 strategies)
  {
    id: 'iron-condor',
    name: 'Iron Condor',
    category: 'options',
    description: 'Neutral options strategy with limited risk',
    sharpeRatio: 1.8,
    return: 21.3,
    maxDrawdown: 11.5,
    winRate: 61.4,
    status: 'active',
    tags: ['options', 'iron-condor'],
    lastUpdated: '2024-01-18'
  },
  {
    id: 'gamma-scalping',
    name: 'Gamma Scalping',
    category: 'options',
    description: 'Delta hedging for gamma profits',
    sharpeRatio: 2.1,
    return: 19.8,
    maxDrawdown: 10.2,
    winRate: 64.7,
    status: 'active',
    tags: ['options', 'gamma', 'hedging'],
    lastUpdated: '2024-01-20'
  },
  {
    id: 'volatility-trading',
    name: 'Volatility Trading',
    category: 'options',
    description: 'Pure volatility directional trading',
    sharpeRatio: 1.6,
    return: 24.6,
    maxDrawdown: 15.3,
    winRate: 58.9,
    status: 'active',
    tags: ['options', 'volatility'],
    lastUpdated: '2024-01-19'
  }
]

