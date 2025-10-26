# The Ultimate Algorithmic Trading Encyclopedia
# Complete Theory + Production Code for ALL 245+ Strategies

"""
The Ultimate Algorithmic Trading Encyclopedia

This package provides comprehensive implementations of 245+ trading strategies
including statistical arbitrage, momentum, mean reversion, market making,
arbitrage, options, crypto, machine learning, and event-driven strategies.

Features:
- Production-ready implementations
- Comprehensive backtesting framework
- Advanced quantitative metrics
- Multi-exchange integration
- Risk management systems
- Performance monitoring
- Comprehensive documentation

Author: The Ultimate Algorithmic Trading Encyclopedia Team
Version: 1.0.0
License: MIT
"""

__version__ = "1.0.0"
__author__ = "The Ultimate Algorithmic Trading Encyclopedia Team"
__email__ = "contact@algorithmictradingencyclopedia.com"
__license__ = "MIT"

# Core modules
from . import core
from . import strategies
from . import infrastructure
from . import backtesting
from . import exchange_integration
from . import visualization
from . import case_studies

__all__ = [
    "core",
    "strategies", 
    "infrastructure",
    "backtesting",
    "exchange_integration",
    "visualization",
    "case_studies"
]
