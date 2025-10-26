"""
Comprehensive trading strategies implementation.

This module contains 245+ trading strategies organized by category:
- Statistical Arbitrage: Pairs trading, cointegration, PCA-based strategies
- Momentum: Trend following, dual momentum, risk parity momentum
- Mean Reversion: RSI, Z-score, Hurst exponent, GARCH-based strategies
- Market Making: Avellaneda-Stoikov, inventory management, adverse selection
- Arbitrage: ETF, FX, futures-cash, calendar spread, cross-exchange
- Options: Iron condor, gamma scalping, delta hedging, volatility trading
- Crypto: MEV, DEX-CEX arbitrage, funding rate arbitrage, DeFi strategies
- Machine Learning: Random Forest, LSTM, reinforcement learning, ensemble methods
- Event-Driven: Earnings, news sentiment, insider trading, M&A strategies
- Illegal: Educational implementations of illegal strategies (for research only)
"""

from . import statistical_arbitrage
from . import momentum
from . import mean_reversion
from . import market_making
from . import arbitrage
from . import options
from . import crypto
from . import ml
from . import event_driven
from . import illegal

__all__ = [
    "statistical_arbitrage",
    "momentum",
    "mean_reversion", 
    "market_making",
    "arbitrage",
    "options",
    "crypto",
    "ml",
    "event_driven",
    "illegal"
]
