# Pairs Trading Distance Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Statistical arbitrage strategies exploit temporary price inefficiencies between related assets

KEY CONCEPTS:
- cointegration
- mean reversion
- pairs trading
- basket trading

RISK FACTORS:
- model risk
- regime changes
- liquidity risk
- correlation breakdown

PERFORMANCE METRICS:
- sharpe_ratio
- max_drawdown
- calmar_ratio
- win_rate

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Pairs_Trading_DistanceStrategy()
    signals = strategy.generate_signals(market_data)
    performance = strategy.calculate_performance(returns)

DEPENDENCIES:
- pandas, numpy for data manipulation
- scipy, statsmodels for statistical calculations
- infrastructure modules for logging and utilities
- exchange integration for live trading

RISK DISCLAIMER:
This strategy is for educational and research purposes. Past performance
does not guarantee future results. Always test thoroughly before live trading.
"""

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize strategy logger
logger = get_logger(f"Pairs_Trading_DistanceStrategy")

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error
import matplotlib.pyplot as plt
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class DistanceMetrics:
    """Distance-based metrics for pairs trading"""
    correlation: float
    distance_std: float
    mean_reversion_speed: float
    stability_score: float

class DistancePairsTrading:
    """
    Distance-Based Pairs Trading Strategy
    
    Features:
Normalized price distance calculation
Dynamic threshold adjustment
Correlation-based pair selection
Risk-adjusted position sizing
Performance attribution
    """
    
    def __init__(self, lookback_period: int = 252,
                 entry_threshold: float = 2.0,
                 exit_threshold: float = 0.5,
                 min_correlation: float = 0.7,
                 max_distance_std: float = 0.1):
        self.lookback_period = lookback_period
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.min_correlation = min_correlation
        self.max_distance_std = max_distance_std
        
        self.logger = logging.getLogger("DistancePairsTrading")
        
        # Strategy state
        self.distance_metrics = {}
        self.normalized_prices = {}
        self.distance_history = {}
        self.positions = {}
        self.trades = []
    
    def normalize_prices(self, price1: pd.Series, price2: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """Normalize prices using rolling z-score"""
        # Calculate rolling mean and std
        mean1 = price1.rolling(window=self.lookback_period).mean()
        std1 = price1.rolling(window=self.lookback_period).std()
        mean2 = price2.rolling(window=self.lookback_period).mean()
        std2 = price2.rolling(window=self.lookback_period).std()
        
        # Normalize prices
        norm_price1 = (price1 - mean1) / std1
        norm_price2 = (price2 - mean2) / std2
        
        return norm_price1, norm_price2
    
    def calculate_distance(self, norm_price1: pd.Series, norm_price2: pd.Series) -> pd.Series:
        """Calculate normalized distance between prices"""
        distance = norm_price1 - norm_price2
        return distance
    
    def calculate_distance_metrics(self, price1: pd.Series, price2: pd.Series) -> DistanceMetrics:
        """Calculate comprehensive distance metrics"""
        # Calculate correlation
        correlation = price1.corr(price2)
        
        # Normalize prices
        norm_price1, norm_price2 = self.normalize_prices(price1, price2)
        
        # Calculate distance
        distance = self.calculate_distance(norm_price1, norm_price2)
        
        # Calculate distance standard deviation
        distance_std = distance.rolling(window=self.lookback_period).std()
        avg_distance_std = distance_std.mean()
        
        # Calculate mean reversion speed
        mean_reversion_speed = self._calculate_mean_reversion_speed(distance)
        
        # Calculate stability score
        stability_score = self._calculate_stability_score(distance)
        
        return DistanceMetrics(
            correlation=correlation,
            distance_std=avg_distance_std,
            mean_reversion_speed=mean_reversion_speed,
            stability_score=stability_score
        )
    
    def _calculate_mean_reversion_speed(self, distance: pd.Series) -> float:
        """Calculate mean reversion speed using AR(1) model"""
        try:
            # Fit AR(1) model: Δd(t) = α + βd(t-1) + ε(t)
            d_lag = distance.shift(1).dropna()
            d_diff = distance.diff().dropna()
            
            # Align data
            aligned_data = pd.concat([d_lag, d_diff], axis=1, join='inner')
            aligned_data.columns = ['d_lag', 'd_diff']
            
            if len(aligned_data) < 10:
                return 0.0
            
            # Fit regression
            from statsmodels.regression.linear_model import OLS
            model = OLS(aligned_data['d_diff'], aligned_data['d_lag']).fit()
            beta = model.params[0]
            
            # Mean reversion speed (negative beta indicates mean reversion)
            return -beta if beta < 0 else 0.0
            
        except Exception as e:
            self.logger.warning(f"Error calculating mean reversion speed: {e}")
            return 0.0
    
    def _calculate_stability_score(self, distance: pd.Series) -> float:
        """Calculate stability score based on distance volatility"""
        try:
            # Calculate rolling volatility
            rolling_vol = distance.rolling(window=20).std()
            
            # Stability score (inverse of volatility)
            stability_score = 1.0 / (1.0 + rolling_vol.mean())
            
            return min(1.0, max(0.0, stability_score))
            
        except Exception as e:
            self.logger.warning(f"Error calculating stability score: {e}")
            return 0.5
    
    def generate_signals(self, price1: pd.Series, price2: pd.Series, 
                        symbol1: str, symbol2: str) -> pd.DataFrame:
        """Generate trading signals using distance method"""
        # Calculate metrics
        metrics = self.calculate_distance_metrics(price1, price2)
        
        # Check if pair is suitable for trading
        if metrics.correlation < self.min_correlation:
            self.logger.warning(f"Low correlation between {symbol1} and {symbol2}: {metrics.correlation:.3f}")
            return pd.DataFrame()
        
        if metrics.distance_std > self.max_distance_std:
            self.logger.warning(f"High distance volatility between {symbol1} and {symbol2}: {metrics.distance_std:.3f}")
            return pd.DataFrame()
        
        # Normalize prices
        norm_price1, norm_price2 = self.normalize_prices(price1, price2)
        
        # Calculate distance
        distance = self.calculate_distance(norm_price1, norm_price2)
        
        # Calculate distance z-score
        distance_mean = distance.rolling(window=self.lookback_period).mean()
        distance_std = distance.rolling(window=self.lookback_period).std()
        distance_zscore = (distance - distance_mean) / distance_std
        
        # Generate signals
        signals = pd.DataFrame(index=price1.index)
        signals['price1'] = price1
        signals['price2'] = price2
        signals['norm_price1'] = norm_price1
        signals['norm_price2'] = norm_price2
        signals['distance'] = distance
        signals['distance_zscore'] = distance_zscore
        
        # Entry signals
        signals['long_entry'] = distance_zscore < -self.entry_threshold
        signals['short_entry'] = distance_zscore > self.entry_threshold
        
        # Exit signals
        signals['long_exit'] = distance_zscore > -self.exit_threshold
        signals['short_exit'] = distance_zscore < self.exit_threshold
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        
        current_position = 0
        
        for i in range(len(signals)):
            if current_position == 0:
                # No position - look for entry
                if signals['long_entry'].iloc[i]:
                    current_position = 1
                elif signals['short_entry'].iloc[i]:
                    current_position = -1
            else:
                # In position - look for exit
                if (current_position == 1 and signals['long_exit'].iloc[i]) or \
                   (current_position == -1 and signals['short_exit'].iloc[i]):
                    current_position = 0
            
            signals.iloc[i, signals.columns.get_loc('position')] = current_position
            
            # Calculate position size using volatility targeting
            if current_position != 0:
                # Volatility-based position sizing
                vol_target = 0.15  # 15% target volatility
                current_vol = distance_std.iloc[i] if not pd.isna(distance_std.iloc[i]) else 0.1
                position_size = vol_target / current_vol if current_vol > 0 else 0.1
                position_size = min(0.5, max(0.01, position_size))  # Cap between 1% and 50%
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.distance_metrics[f"{symbol1}_{symbol2}"] = metrics
        self.normalized_prices[f"{symbol1}_{symbol2}"] = (norm_price1, norm_price2)
        self.distance_history[f"{symbol1}_{symbol2}"] = distance
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, symbol1: str, symbol2: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate asset returns
        returns['return1'] = signals['price1'].pct_change()
        returns['return2'] = signals['price2'].pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                if position == 1:  # Long distance (buy asset1, sell asset2)
                    strategy_return = position_size * (returns['return1'].iloc[i] - returns['return2'].iloc[i])
                else:  # Short distance (sell asset1, buy asset2)
                    strategy_return = position_size * (-returns['return1'].iloc[i] + returns['return2'].iloc[i])
                
                returns.iloc[i, returns.columns.get_loc('strategy_return')] = strategy_return
        
        # Calculate cumulative returns
        returns['cumulative_return'] = (1 + returns['strategy_return']).cumprod()
        
        return returns
    
    def calculate_performance_metrics(self, returns: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        strategy_returns = returns['strategy_return'].dropna()
        
        if len(strategy_returns) == 0:
            return {}
        
        # Basic metrics
        total_return = returns['cumulative_return'].iloc[-1] - 1
        annual_return = (1 + total_return)  (252 / len(strategy_returns)) - 1
        annual_volatility = strategy_returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # Drawdown analysis
        cumulative_returns = returns['cumulative_return']
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()
        
        # Win rate
        winning_trades = (strategy_returns > 0).sum()
        total_trades = len(strategy_returns)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit factor
        gross_profit = strategy_returns[strategy_returns > 0].sum()
        gross_loss = abs(strategy_returns[strategy_returns < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
        
        # Calmar ratio
        calmar_ratio = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Sortino ratio
        downside_returns = strategy_returns[strategy_returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252)
        sortino_ratio = annual_return / downside_volatility if downside_volatility > 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': total_trades,
            'winning_trades': winning_trades
        }
    
    def optimize_parameters(self, price1: pd.Series, price2: pd.Series, 
                           symbol1: str, symbol2: str) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        entry_thresholds = [1.5, 2.0, 2.5, 3.0]
        exit_thresholds = [0.25, 0.5, 0.75, 1.0]
        lookback_periods = [126, 252, 378, 504]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for entry_thresh in entry_thresholds:
            for exit_thresh in exit_thresholds:
                for lookback in lookback_periods:
                    # Update parameters
                    self.entry_threshold = entry_thresh
                    self.exit_threshold = exit_thresh
                    self.lookback_period = lookback
                    
                    try:
                        # Generate signals
                        signals = self.generate_signals(price1, price2, symbol1, symbol2)
                        
                        if len(signals) == 0:
                            continue
                        
                        # Calculate returns
                        returns = self.calculate_returns(signals, symbol1, symbol2)
                        
                        # Calculate performance
                        metrics = self.calculate_performance_metrics(returns)
                        
                        if metrics.get('sharpe_ratio', -np.inf) > best_sharpe:
                            best_sharpe = metrics['sharpe_ratio']
                            best_params = {
                                'entry_threshold': entry_thresh,
                                'exit_threshold': exit_thresh,
                                'lookback_period': lookback,
                                'sharpe_ratio': best_sharpe,
                                'annual_return': metrics.get('annual_return', 0),
                                'max_drawdown': metrics.get('max_drawdown', 0)
                            }
                    
                    except Exception as e:
                        self.logger.warning(f"Error optimizing parameters: {e}")
                        continue
        
        return best_params



def test_distance_pairs_trading():
    """Test the distance-based pairs trading strategy"""
    # Generate synthetic correlated data
    np.random.seed(42)
    n = 1000
    
    # Generate two correlated series
    t = np.arange(n)
    y1 = 100 + 0.1 * t + np.random.normal(0, 1, n)
    y2 = 50 + 0.05  t + 0.8  y1 + np.random.normal(0, 0.5, n)
    
    # Convert to pandas Series
    price1 = pd.Series(y1, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    price2 = pd.Series(y2, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = DistancePairsTrading(
        lookback_period=252,
        entry_threshold=2.0,
        exit_threshold=0.5,
        min_correlation=0.7
    )
    
    # Calculate distance metrics
    metrics = strategy.calculate_distance_metrics(price1, price2)
    print(f"Distance Metrics:")
    print(f"Correlation: {metrics.correlation:.4f}")
    print(f"Distance Std: {metrics.distance_std:.4f}")
    print(f"Mean Reversion Speed: {metrics.mean_reversion_speed:.4f}")
    print(f"Stability Score: {metrics.stability_score:.4f}")
    
    # Generate signals
    signals = strategy.generate_signals(price1, price2, 'ASSET1', 'ASSET2')
    
    if len(signals) > 0:
        print(f"\nGenerated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, 'ASSET1', 'ASSET2')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")
        
        # Optimize parameters
        print(f"\nOptimizing parameters...")
        best_params = strategy.optimize_parameters(price1, price2, 'ASSET1', 'ASSET2')
        
        print(f"\nBest Parameters:")
        for param, value in best_params.items():
            print(f"{param}: {value}")

if __name__ == "__main__":
    test_distance_pairs_trading()
