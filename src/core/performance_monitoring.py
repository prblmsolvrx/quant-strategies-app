# Performance Monitoring Module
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

class PerformanceMonitor:
    """Comprehensive performance monitoring system for algorithmic trading"""
    
    def __init__(self):
        """Initialize performance monitor"""
        self.metrics = {}
        self.trades = []
        
        logger.info("Performance monitor initialized")
    
    @log_function_calls
    def calculate_sharpe_ratio(self, returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio"""
        if len(returns) == 0 or np.std(returns) == 0:
            return 0.0
        
        excess_returns = returns - risk_free_rate / 252
        sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        
        logger.info(f"Sharpe ratio calculated: {sharpe:.4f}")
        return sharpe
    
    @log_function_calls
    def calculate_max_drawdown(self, returns: np.ndarray) -> float:
        """Calculate maximum drawdown"""
        if len(returns) == 0:
            return 0.0
        
        cumulative = np.cumprod(1 + returns)
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        
        max_dd = np.min(drawdown)
        logger.info(f"Maximum drawdown calculated: {max_dd:.4f}")
        return max_dd

def test_performance_monitor():
    """Test the performance monitoring system"""
    logger.info("Testing performance monitoring system...")
    
    # Create performance monitor
    monitor = PerformanceMonitor()
    
    # Generate test returns
    returns = np.random.normal(0.001, 0.02, 1000)
    
    # Calculate metrics
    sharpe = monitor.calculate_sharpe_ratio(returns)
    max_dd = monitor.calculate_max_drawdown(returns)
    
    logger.info(f"Sharpe ratio: {sharpe:.4f}, Max drawdown: {max_dd:.4f}")

if __name__ == "__main__":
    test_performance_monitor()
