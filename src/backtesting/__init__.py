"""
Comprehensive backtesting framework for all trading strategies.

This module provides:
- Comprehensive backtesting framework supporting all 245+ strategies
- Advanced quantitative metrics (50+ metrics)
- Strategy-specific adapters for different strategy types
- Automated backtesting pipeline
- Comprehensive reporting and visualization
- Multi-strategy portfolio backtesting
"""

from . import comprehensive_backtesting_framework
from . import automated_pipeline
from . import backtrader_framework
from . import metrics
from . import reporting
from . import core

__all__ = [
    "comprehensive_backtesting_framework",
    "automated_pipeline",
    "backtrader_framework",
    "metrics",
    "reporting", 
    "core"
]
