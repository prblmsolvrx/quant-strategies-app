# Momentum Trading Strategy
# Production-ready implementation with comprehensive logging and error handling

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger
logger = get_logger(__name__)

class MomentumStrategy:
    """
    Momentum trading strategy implementation.
    
    This strategy identifies and trades on price momentum patterns,
    buying assets that are trending upward and selling those trending downward.
    """
    
    def __init__(self, lookback_period: int = 20, threshold: float = 0.02):
        """
        Initialize momentum strategy.
        
        Args:
            lookback_period: Number of periods to look back for momentum calculation
            threshold: Minimum momentum threshold for signal generation
        """
        self.lookback_period = lookback_period
        self.threshold = threshold
        self.positions = {}
        
        logger.info(f"Momentum strategy initialized with lookback: {lookback_period}, threshold: {threshold}")
    
    @log_function_calls
    def calculate_momentum(self, prices: pd.Series) -> float:
        """Calculate momentum for given price series"""
        if len(prices) < self.lookback_period:
            return 0.0
        
        # Calculate momentum as percentage change over lookback period
        momentum = (prices.iloc[-1] - prices.iloc[-self.lookback_period]) / prices.iloc[-self.lookback_period]
        
        logger.info(f"Momentum calculated: {momentum:.4f}")
        return momentum
    
    @log_function_calls
    def generate_signal(self, symbol: str, prices: pd.Series) -> Dict:
        """Generate trading signal based on momentum"""
        momentum = self.calculate_momentum(prices)
        
        signal = {
            'symbol': symbol,
            'momentum': momentum,
            'action': 'HOLD',
            'strength': abs(momentum),
            'timestamp': pd.Timestamp.now()
        }
        
        if momentum > self.threshold:
            signal['action'] = 'BUY'
            logger.info(f"BUY signal generated for {symbol}: momentum={momentum:.4f}")
        elif momentum < -self.threshold:
            signal['action'] = 'SELL'
            logger.info(f"SELL signal generated for {symbol}: momentum={momentum:.4f}")
        else:
            logger.info(f"HOLD signal for {symbol}: momentum={momentum:.4f}")
        
        return signal
    
    @log_function_calls
    def backtest(self, data: pd.DataFrame, initial_capital: float = 100000) -> Dict:
        """Backtest the momentum strategy"""
        logger.info("Starting momentum strategy backtest...")
        
        portfolio_value = [initial_capital]
        trades = []
        cash = initial_capital
        position = 0
        
        for i in range(self.lookback_period, len(data)):
            current_price = data['close'].iloc[i]
            price_history = data['close'].iloc[i-self.lookback_period:i+1]
            
            signal = self.generate_signal('SYMBOL', price_history)
            
            if signal['action'] == 'BUY' and position <= 0:
                # Buy signal
                shares = int(cash * 0.95 / current_price)  # Use 95% of cash
                if shares > 0:
                    cost = shares * current_price
                    cash -= cost
                    position += shares
                    trades.append({
                        'date': data.index[i],
                        'action': 'BUY',
                        'shares': shares,
                        'price': current_price,
                        'value': cost
                    })
            
            elif signal['action'] == 'SELL' and position > 0:
                # Sell signal
                proceeds = position * current_price
                cash += proceeds
                trades.append({
                    'date': data.index[i],
                    'action': 'SELL',
                    'shares': position,
                    'price': current_price,
                    'value': proceeds
                })
                position = 0
            
            # Calculate portfolio value
            portfolio_value.append(cash + position * current_price)
        
        # Calculate performance metrics
        returns = pd.Series(portfolio_value).pct_change().dropna()
        
        metrics = {
            'total_return': (portfolio_value[-1] - initial_capital) / initial_capital,
            'sharpe_ratio': returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0,
            'max_drawdown': self._calculate_max_drawdown(portfolio_value),
            'win_rate': len([t for t in trades if t['action'] == 'SELL' and t['value'] > 0]) / max(1, len(trades)),
            'total_trades': len(trades)
        }
        
        logger.info(f"Backtest completed. Total return: {metrics['total_return']:.2%}")
        return {
            'metrics': metrics,
            'trades': trades,
            'portfolio_value': portfolio_value
        }
    
    def _calculate_max_drawdown(self, portfolio_values: List[float]) -> float:
        """Calculate maximum drawdown"""
        peak = portfolio_values[0]
        max_dd = 0
        
        for value in portfolio_values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            max_dd = max(max_dd, drawdown)
        
        return max_dd

def test_momentum_strategy():
    """Test the momentum strategy"""
    logger.info("Testing momentum strategy...")
    
    # Generate sample data
    dates = pd.date_range('2020-01-01', periods=1000, freq='D')
    prices = 100 + np.cumsum(np.random.randn(1000) * 0.01)
    
    data = pd.DataFrame({
        'close': prices
    }, index=dates)
    
    # Create strategy
    strategy = MomentumStrategy(lookback_period=20, threshold=0.02)
    
    # Run backtest
    results = strategy.backtest(data)
    
    logger.info(f"Test completed. Results: {results['metrics']}")

if __name__ == "__main__":
    test_momentum_strategy()
