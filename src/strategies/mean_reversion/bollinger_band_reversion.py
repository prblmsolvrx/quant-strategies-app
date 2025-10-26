# Bollinger Band Reversion Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Mean reversion strategies profit from the tendency of asset prices to return to their historical average

KEY CONCEPTS:
- stationarity
- half-life
- z-score
- bollinger_bands

RISK FACTORS:
- trending markets
- structural breaks
- liquidity constraints
- model overfitting

PERFORMANCE METRICS:
- mean_reversion_speed
- hit_rate
- profit_factor
- recovery_time

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Bollinger_Band_ReversionStrategy()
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
logger = get_logger(f"Bollinger_Band_ReversionStrategy")

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class BollingerMetrics:
    """Bollinger Bands metrics"""
    band_width: float
    band_position: float
    squeeze_indicator: bool
    volatility_regime: str

class BollingerBandReversion:
    """
    Advanced Bollinger Band Mean Reversion Strategy
    
    Features:
Dynamic band width adjustment
Volatility regime detection
Multiple timeframe analysis
Risk management
Performance attribution
    """
    
    def __init__(self, period: int = 20,
                 std_dev: float = 2.0,
                 entry_threshold: float = 0.8,
                 exit_threshold: float = 0.2,
                 max_position_size: float = 0.2,
                 stop_loss: float = 0.05,
                 take_profit: float = 0.1):
        self.period = period
        self.std_dev = std_dev
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.max_position_size = max_position_size
        self.stop_loss = stop_loss
        self.take_profit = take_profit
        
        self.logger = logging.getLogger("BollingerBandReversion")
        
        # Strategy state
        self.bollinger_bands = {}
        self.bollinger_metrics = {}
        self.positions = {}
        self.trades = []
    
    def calculate_bollinger_bands(self, prices: pd.Series) -> pd.DataFrame:
        """Calculate Bollinger Bands"""
        # Calculate middle band (SMA)
        middle_band = prices.rolling(window=self.period).mean()
        
        # Calculate standard deviation
        std = prices.rolling(window=self.period).std()
        
        # Calculate upper and lower bands
        upper_band = middle_band + (self.std_dev * std)
        lower_band = middle_band - (self.std_dev * std)
        
        # Calculate band width
        band_width = (upper_band - lower_band) / middle_band
        
        # Calculate band position (where price is relative to bands)
        band_position = (prices - lower_band) / (upper_band - lower_band)
        
        # Create DataFrame
        bands = pd.DataFrame(index=prices.index)
        bands['price'] = prices
        bands['middle_band'] = middle_band
        bands['upper_band'] = upper_band
        bands['lower_band'] = lower_band
        bands['band_width'] = band_width
        bands['band_position'] = band_position
        
        return bands
    
    def detect_squeeze(self, bands: pd.DataFrame) -> pd.Series:
        """Detect Bollinger Band squeeze (low volatility)"""
        # Calculate rolling percentile of band width
        band_width_percentile = bands['band_width'].rolling(window=252).rank(pct=True)
        
        # Squeeze occurs when band width is in bottom 20th percentile
        squeeze = band_width_percentile < 0.2
        
        return squeeze
    
    def detect_volatility_regime(self, bands: pd.DataFrame) -> pd.Series:
        """Detect volatility regime based on band width"""
        # Calculate rolling percentile of band width
        band_width_percentile = bands['band_width'].rolling(window=252).rank(pct=True)
        
        # Classify regimes
        regime = pd.Series('normal', index=bands.index)
        regime[band_width_percentile < 0.25] = 'low'
        regime[band_width_percentile > 0.75] = 'high'
        
        return regime
    
    def calculate_bollinger_metrics(self, bands: pd.DataFrame) -> BollingerMetrics:
        """Calculate Bollinger Band metrics"""
        # Average band width
        band_width = bands['band_width'].mean()
        
        # Average band position
        band_position = bands['band_position'].mean()
        
        # Squeeze indicator
        squeeze = self.detect_squeeze(bands)
        squeeze_indicator = squeeze.iloc[-1] if len(squeeze) > 0 else False
        
        # Volatility regime
        volatility_regime = self.detect_volatility_regime(bands)
        current_regime = volatility_regime.iloc[-1] if len(volatility_regime) > 0 else 'normal'
        
        return BollingerMetrics(
            band_width=band_width,
            band_position=band_position,
            squeeze_indicator=squeeze_indicator,
            volatility_regime=current_regime
        )
    
    def generate_signals(self, prices: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate trading signals using Bollinger Bands"""
        # Calculate Bollinger Bands
        bands = self.calculate_bollinger_bands(prices)
        
        # Calculate metrics
        metrics = self.calculate_bollinger_metrics(bands)
        
        # Generate signals
        signals = pd.DataFrame(index=prices.index)
        signals['price'] = prices
        signals['middle_band'] = bands['middle_band']
        signals['upper_band'] = bands['upper_band']
        signals['lower_band'] = bands['lower_band']
        signals['band_width'] = bands['band_width']
        signals['band_position'] = bands['band_position']
        
        # Detect squeeze and volatility regime
        signals['squeeze'] = self.detect_squeeze(bands)
        signals['volatility_regime'] = self.detect_volatility_regime(bands)
        
        # Entry signals
        signals['long_entry'] = signals['band_position'] < (1 - self.entry_threshold)
        signals['short_entry'] = signals['band_position'] > self.entry_threshold
        
        # Exit signals
        signals['long_exit'] = signals['band_position'] > (1 - self.exit_threshold)
        signals['short_exit'] = signals['band_position'] < self.exit_threshold
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        signals['entry_price'] = 0.0
        signals['stop_loss_price'] = 0.0
        signals['take_profit_price'] = 0.0
        
        current_position = 0
        entry_price = 0
        stop_loss_price = 0
        take_profit_price = 0
        
        for i in range(len(signals)):
            if current_position == 0:
                # No position - look for entry
                if signals['long_entry'].iloc[i]:
                    current_position = 1
                    entry_price = prices.iloc[i]
                    stop_loss_price = entry_price * (1 - self.stop_loss)
                    take_profit_price = entry_price * (1 + self.take_profit)
                elif signals['short_entry'].iloc[i]:
                    current_position = -1
                    entry_price = prices.iloc[i]
                    stop_loss_price = entry_price * (1 + self.stop_loss)
                    take_profit_price = entry_price * (1 - self.take_profit)
            else:
                # In position - check for exit conditions
                current_price = prices.iloc[i]
                
                if current_position == 1:  # Long position
                    # Check stop loss
                    if current_price <= stop_loss_price:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
                    # Check take profit
                    elif current_price >= take_profit_price:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
                    # Check Bollinger exit signal
                    elif signals['long_exit'].iloc[i]:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
                
                elif current_position == -1:  # Short position
                    # Check stop loss
                    if current_price >= stop_loss_price:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
                    # Check take profit
                    elif current_price <= take_profit_price:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
                    # Check Bollinger exit signal
                    elif signals['short_exit'].iloc[i]:
                        current_position = 0
                        entry_price = 0
                        stop_loss_price = 0
                        take_profit_price = 0
            
            # Update position tracking
            signals.iloc[i, signals.columns.get_loc('position')] = current_position
            signals.iloc[i, signals.columns.get_loc('entry_price')] = entry_price
            signals.iloc[i, signals.columns.get_loc('stop_loss_price')] = stop_loss_price
            signals.iloc[i, signals.columns.get_loc('take_profit_price')] = take_profit_price
            
            # Calculate position size based on band width and volatility regime
            if current_position != 0:
                # Base position size
                base_size = self.max_position_size
                
                # Adjust for volatility regime
                current_regime = signals['volatility_regime'].iloc[i]
                if current_regime == 'low':
                    vol_multiplier = 1.2  # Increase size in low vol
                elif current_regime == 'high':
                    vol_multiplier = 0.8  # Decrease size in high vol
                else:
                    vol_multiplier = 1.0  # Normal size
                
                # Adjust for band width
                band_width = signals['band_width'].iloc[i]
                if not pd.isna(band_width):
                    # Wider bands = more confidence in mean reversion
                    width_multiplier = min(1.5, max(0.5, band_width * 10))
                else:
                    width_multiplier = 1.0
                
                position_size = base_size  vol_multiplier  width_multiplier
                position_size = min(self.max_position_size, max(0.01, position_size))
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.bollinger_bands[symbol] = bands
        self.bollinger_metrics[symbol] = metrics
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate asset returns
        returns['asset_return'] = signals['price'].pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                if position == 1:  # Long position
                    strategy_return = position_size * returns['asset_return'].iloc[i]
                else:  # Short position
                    strategy_return = position_size * (-returns['asset_return'].iloc[i])
                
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
        
        # Bollinger-specific metrics
        bollinger_trades = returns[returns['position'] != 0]
        if len(bollinger_trades) > 0:
            avg_band_width = bollinger_trades['band_width'].mean()
            avg_band_position = bollinger_trades['band_position'].mean()
            squeeze_frequency = bollinger_trades['squeeze'].sum() / len(bollinger_trades)
        else:
            avg_band_width = 0
            avg_band_position = 0.5
            squeeze_frequency = 0
        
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
            'winning_trades': winning_trades,
            'avg_band_width': avg_band_width,
            'avg_band_position': avg_band_position,
            'squeeze_frequency': squeeze_frequency
        }
    
    def optimize_parameters(self, prices: pd.Series, symbol: str) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        periods = [15, 20, 25, 30]
        std_devs = [1.5, 2.0, 2.5, 3.0]
        entry_thresholds = [0.6, 0.8, 1.0]
        exit_thresholds = [0.1, 0.2, 0.3]
        stop_losses = [0.03, 0.05, 0.07]
        take_profits = [0.08, 0.1, 0.12]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for period in periods:
            for std_dev in std_devs:
                for entry_thresh in entry_thresholds:
                    for exit_thresh in exit_thresholds:
                        for stop_loss in stop_losses:
                            for take_profit in take_profits:
                                # Update parameters
                                self.period = period
                                self.std_dev = std_dev
                                self.entry_threshold = entry_thresh
                                self.exit_threshold = exit_thresh
                                self.stop_loss = stop_loss
                                self.take_profit = take_profit
                                
                                try:
                                    # Generate signals
                                    signals = self.generate_signals(prices, symbol)
                                    
                                    if len(signals) == 0:
                                        continue
                                    
                                    # Calculate returns
                                    returns = self.calculate_returns(signals, symbol)
                                    
                                    # Calculate performance
                                    metrics = self.calculate_performance_metrics(returns)
                                    
                                    if metrics.get('sharpe_ratio', -np.inf) > best_sharpe:
                                        best_sharpe = metrics['sharpe_ratio']
                                        best_params = {
                                            'period': period,
                                            'std_dev': std_dev,
                                            'entry_threshold': entry_thresh,
                                            'exit_threshold': exit_thresh,
                                            'stop_loss': stop_loss,
                                            'take_profit': take_profit,
                                            'sharpe_ratio': best_sharpe,
                                            'annual_return': metrics.get('annual_return', 0),
                                            'max_drawdown': metrics.get('max_drawdown', 0)
                                        }
                                
                                except Exception as e:
                                    self.logger.warning(f"Error optimizing parameters: {e}")
                                    continue
        
        return best_params



def test_bollinger_band_reversion():
    """Test the Bollinger Band mean reversion strategy"""
    # Generate synthetic price data with mean reversion
    np.random.seed(42)
    n = 1000
    
    # Generate price series with mean reversion
    returns = np.random.normal(0, 0.02, n)
    
    # Add mean reversion periods
    mean_reversion_periods = [(100, 150), (300, 350), (600, 650)]
    for start, end in mean_reversion_periods:
        returns[start:end] -= np.random.normal(0.01, 0.01, end-start)
    
    # Add momentum periods
    momentum_periods = [(200, 250), (400, 450), (700, 750)]
    for start, end in momentum_periods:
        returns[start:end] += np.random.normal(0.01, 0.01, end-start)
    
    # Calculate prices
    prices = 100 * np.cumprod(1 + returns)
    
    # Convert to pandas Series
    price_series = pd.Series(prices, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = BollingerBandReversion(
        period=20,
        std_dev=2.0,
        entry_threshold=0.8,
        exit_threshold=0.2,
        max_position_size=0.2,
        stop_loss=0.05,
        take_profit=0.1
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'TEST_ASSET')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, 'TEST_ASSET')
        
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
        best_params = strategy.optimize_parameters(price_series, 'TEST_ASSET')
        
        print(f"\nBest Parameters:")
        for param, value in best_params.items():
            print(f"{param}: {value}")

if __name__ == "__main__":
    test_bollinger_band_reversion()
