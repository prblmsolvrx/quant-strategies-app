# Mean Reversion Trading Strategy
# Production-ready implementation with comprehensive logging and error handling

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger
logger = get_logger(__name__)

class MeanReversionStrategy:
    """
    Mean reversion trading strategy implementation.
    
    This strategy identifies assets that have deviated significantly from their
    mean and trades on the expectation that they will revert to the mean.
    """
    
    def __init__(self, lookback_period: int = 20, z_score_threshold: float = 2.0):
        """
        Initialize mean reversion strategy.
        
        Args:
            lookback_period: Number of periods to look back for mean calculation
            z_score_threshold: Z-score threshold for signal generation
        """
        self.lookback_period = lookback_period
        self.z_score_threshold = z_score_threshold
        self.positions = {}
        
        logger.info(f"Mean reversion strategy initialized with lookback: {lookback_period}, threshold: {z_score_threshold}")
    
    @log_function_calls
    def calculate_z_score(self, prices: pd.Series) -> float:
        """Calculate Z-score for given price series"""
        if len(prices) < self.lookback_period:
            return 0.0
        
        # Calculate rolling mean and standard deviation
        rolling_mean = prices.rolling(window=self.lookback_period).mean().iloc[-1]
        rolling_std = prices.rolling(window=self.lookback_period).std().iloc[-1]
        
        if rolling_std == 0:
            return 0.0
        
        # Calculate Z-score
        z_score = (prices.iloc[-1] - rolling_mean) / rolling_std
        
        logger.info(f"Z-score calculated: {z_score:.4f}")
        return z_score
    
    @log_function_calls
    def generate_signal(self, symbol: str, prices: pd.Series) -> Dict:
        """Generate trading signal based on mean reversion"""
        z_score = self.calculate_z_score(prices)
        
        signal = {
            'symbol': symbol,
            'z_score': z_score,
            'action': 'HOLD',
            'strength': abs(z_score),
            'timestamp': pd.Timestamp.now()
        }
        
        if z_score > self.z_score_threshold:
            signal['action'] = 'SELL'  # Price is too high, expect reversion down
            logger.info(f"SELL signal generated for {symbol}: z_score={z_score:.4f}")
        elif z_score < -self.z_score_threshold:
            signal['action'] = 'BUY'  # Price is too low, expect reversion up
            logger.info(f"BUY signal generated for {symbol}: z_score={z_score:.4f}")
        else:
            logger.info(f"HOLD signal for {symbol}: z_score={z_score:.4f}")
        
        return signal
    
    @log_function_calls
    def backtest(self, data: pd.DataFrame, initial_capital: float = 100000) -> Dict:
        """Backtest the mean reversion strategy"""
        logger.info("Starting mean reversion strategy backtest...")
        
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

def test_mean_reversion_strategy():
    """Test the mean reversion strategy"""
    logger.info("Testing mean reversion strategy...")
    
    # Generate sample data with mean reversion
    dates = pd.date_range('2020-01-01', periods=1000, freq='D')
    base_price = 100
    prices = []
    
    for i in range(1000):
        if i == 0:
            prices.append(base_price)
        else:
            # Mean reverting process
            deviation = prices[-1] - base_price
            reversion = -0.1 * deviation  # Mean reversion coefficient
            noise = np.random.normal(0, 1)
            prices.append(prices[-1] + reversion + noise)
    
    data = pd.DataFrame({
        'close': prices
    }, index=dates)
    
    # Create strategy
    strategy = MeanReversionStrategy(lookback_period=20, z_score_threshold=2.0)
    
    # Run backtest
    results = strategy.backtest(data)
    
    logger.info(f"Test completed. Results: {results['metrics']}")

if __name__ == "__main__":
    test_mean_reversion_strategy()
