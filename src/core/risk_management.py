# Risk Management Module
# Production-ready implementation with comprehensive logging and error handling

import numpy as np
import pandas as pd
from typing import List, Dict, Optional, Tuple
import warnings
warnings.filterwarnings('ignore')

# Import logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger
logger = get_logger(__name__)

class RiskManager:
    """Comprehensive risk management system for algorithmic trading"""
    
    def __init__(self, max_position_size: float = 0.1, max_daily_loss: float = 0.02):
        """
        Initialize risk manager.
        
        Args:
            max_position_size: Maximum position size as fraction of portfolio
            max_daily_loss: Maximum daily loss as fraction of portfolio
        """
        self.max_position_size = max_position_size
        self.max_daily_loss = max_daily_loss
        self.daily_pnl = 0.0
        self.positions = {}
        
        logger.info(f"Risk manager initialized with max position size: {max_position_size}, max daily loss: {max_daily_loss}")
    
    @log_function_calls
    def check_position_size(self, symbol: str, quantity: float, price: float, portfolio_value: float) -> bool:
        """Check if position size is within limits"""
        position_value = abs(quantity * price)
        position_ratio = position_value / portfolio_value
        
        if position_ratio > self.max_position_size:
            logger.warning(f"Position size {position_ratio:.2%} exceeds limit {self.max_position_size:.2%} for {symbol}")
            return False
        
        return True
    
    @log_function_calls
    def check_daily_loss(self, current_pnl: float) -> bool:
        """Check if daily loss is within limits"""
        if current_pnl < -self.max_daily_loss:
            logger.warning(f"Daily loss {current_pnl:.2%} exceeds limit {self.max_daily_loss:.2%}")
            return False
        
        return True
    
    @log_function_calls
    def calculate_var(self, returns: np.ndarray, confidence_level: float = 0.05) -> float:
        """Calculate Value at Risk (VaR)"""
        if len(returns) == 0:
            return 0.0
        
        var = np.percentile(returns, confidence_level * 100)
        logger.info(f"VaR at {confidence_level:.1%} confidence level: {var:.4f}")
        return var
    
    @log_function_calls
    def calculate_cvar(self, returns: np.ndarray, confidence_level: float = 0.05) -> float:
        """Calculate Conditional Value at Risk (CVaR)"""
        if len(returns) == 0:
            return 0.0
        
        var = self.calculate_var(returns, confidence_level)
        cvar = returns[returns <= var].mean()
        logger.info(f"CVaR at {confidence_level:.1%} confidence level: {cvar:.4f}")
        return cvar

def test_risk_manager():
    """Test the risk management system"""
    logger.info("Testing risk management system...")
    
    # Create risk manager
    risk_manager = RiskManager(max_position_size=0.1, max_daily_loss=0.02)
    
    # Test position size check
    portfolio_value = 100000
    quantity = 100
    price = 50
    
    is_valid = risk_manager.check_position_size("AAPL", quantity, price, portfolio_value)
    logger.info(f"Position size check result: {is_valid}")
    
    # Test VaR calculation
    returns = np.random.normal(0, 0.02, 1000)
    var = risk_manager.calculate_var(returns)
    cvar = risk_manager.calculate_cvar(returns)
    
    logger.info(f"VaR: {var:.4f}, CVaR: {cvar:.4f}")

if __name__ == "__main__":
    test_risk_manager()
