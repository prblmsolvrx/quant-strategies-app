"""
Exchange integration system supporting 50+ exchanges worldwide.

This module provides:
- Integration with 50+ exchanges (crypto CEX/DEX, traditional equity, forex, commodities)
- Complete Solana ecosystem integration (Backpack Exchange, Serum, Raydium, Orca, Jupiter, etc.)
- New generation DEX support (AsterDex, Hyperliquid, dYdX, GMX, etc.)
- Secure API key management
- Real-time data feeds and order execution
- Multi-exchange arbitrage detection
"""

from . import exchange_manager
from . import api_key_manager
from . import exchanges

__all__ = [
    "exchange_manager",
    "api_key_manager", 
    "exchanges"
]
