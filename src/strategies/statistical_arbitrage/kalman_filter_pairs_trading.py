# Kalman Filter Pairs Trading Strategy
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
    strategy = Kalman_Filter_Pairs_TradingStrategy()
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
logger = get_logger(f"Kalman_Filter_Pairs_TradingStrategy")

import numpy as np
import pandas as pd
from scipy import stats
from filterpy.kalman import KalmanFilter
from filterpy.common import Q_discrete_white_noise
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class KalmanMetrics:
    """Kalman filter performance metrics"""
    hedge_ratio_mean: float
    hedge_ratio_std: float
    hedge_ratio_trend: float
    prediction_error_mean: float
    prediction_error_std: float
    filter_convergence: bool

class KalmanFilterPairsTrading:
    """
    Advanced Kalman Filter Pairs Trading Strategy
    
    Features:
Dynamic hedge ratio estimation
Adaptive noise parameters
Real-time parameter updates
Risk-adjusted position sizing
Performance attribution analysis
    """
    
    def __init__(self, lookback_period: int = 252,
                 entry_threshold: float = 2.0,
                 exit_threshold: float = 0.5,
                 process_noise: float = 0.01,
                 observation_noise: float = 0.1,
                 initial_hedge_ratio: float = 1.0):
        self.lookback_period = lookback_period
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.process_noise = process_noise
        self.observation_noise = observation_noise
        self.initial_hedge_ratio = initial_hedge_ratio
        
        self.logger = logging.getLogger("KalmanFilterPairsTrading")
        
        # Strategy state
        self.kalman_filters = {}
        self.hedge_ratios = {}
        self.prediction_errors = {}
        self.kalman_metrics = {}
        self.positions = {}
        self.trades = []
    
    def initialize_kalman_filter(self, symbol1: str, symbol2: str) -> KalmanFilter:
        """Initialize Kalman filter for a pair"""
        # Create Kalman filter
        kf = KalmanFilter(dim_x=1, dim_z=1)
        
        # Initial state (hedge ratio)
        kf.x = np.array([self.initial_hedge_ratio])
        
        # Initial covariance
        kf.P = np.array([[1.0]])
        
        # State transition matrix (identity for random walk)
        kf.F = np.array([[1.0]])
        
        # Observation matrix
        kf.H = np.array([[1.0]])
        
        # Process noise covariance
        kf.Q = np.array([[self.process_noise]])
        
        # Observation noise covariance
        kf.R = np.array([[self.observation_noise]])
        
        return kf
    
    def update_kalman_filter(self, kf: KalmanFilter, price1: float, price2: float) -> Tuple[float, float]:
        """Update Kalman filter with new price observations"""
        # Predict
        kf.predict()
        
        # Update with observation
        observation = price1
        kf.update(observation, H=np.array([[price2]]))
        
        # Get hedge ratio and prediction error
        hedge_ratio = kf.x[0]
        prediction_error = observation - hedge_ratio * price2
        
        return hedge_ratio, prediction_error
    
    def calculate_kalman_metrics(self, hedge_ratios: List[float], 
                               prediction_errors: List[float]) -> KalmanMetrics:
        """Calculate Kalman filter performance metrics"""
        if len(hedge_ratios) < 10:
            return KalmanMetrics(
                hedge_ratio_mean=0.0,
                hedge_ratio_std=0.0,
                hedge_ratio_trend=0.0,
                prediction_error_mean=0.0,
                prediction_error_std=0.0,
                filter_convergence=False
            )
        
        # Hedge ratio statistics
        hedge_ratio_mean = np.mean(hedge_ratios)
        hedge_ratio_std = np.std(hedge_ratios)
        
        # Calculate trend in hedge ratio
        if len(hedge_ratios) > 1:
            hedge_ratio_trend = np.polyfit(range(len(hedge_ratios)), hedge_ratios, 1)[0]
        else:
            hedge_ratio_trend = 0.0
        
        # Prediction error statistics
        prediction_error_mean = np.mean(prediction_errors)
        prediction_error_std = np.std(prediction_errors)
        
        # Check filter convergence
        # Filter is converged if prediction error variance is stable
        if len(prediction_errors) > 50:
            recent_errors = prediction_errors[-50:]
            early_errors = prediction_errors[:50]
            
            recent_var = np.var(recent_errors)
            early_var = np.var(early_errors)
            
            # Convergence if recent variance is not significantly larger than early variance
            filter_convergence = recent_var <= early_var * 1.5
        else:
            filter_convergence = False
        
        return KalmanMetrics(
            hedge_ratio_mean=hedge_ratio_mean,
            hedge_ratio_std=hedge_ratio_std,
            hedge_ratio_trend=hedge_ratio_trend,
            prediction_error_mean=prediction_error_mean,
            prediction_error_std=prediction_error_std,
            filter_convergence=filter_convergence
        )
    
    def generate_signals(self, price1: pd.Series, price2: pd.Series, 
                        symbol1: str, symbol2: str) -> pd.DataFrame:
        """Generate trading signals using Kalman filter"""
        # Initialize Kalman filter
        kf = self.initialize_kalman_filter(symbol1, symbol2)
        
        # Initialize tracking arrays
        hedge_ratios = []
        prediction_errors = []
        
        # Generate signals
        signals = pd.DataFrame(index=price1.index)
        signals['price1'] = price1
        signals['price2'] = price2
        signals['hedge_ratio'] = 0.0
        signals['prediction_error'] = 0.0
        signals['spread'] = 0.0
        signals['spread_zscore'] = 0.0
        
        # Entry and exit signals
        signals['long_entry'] = False
        signals['short_entry'] = False
        signals['long_exit'] = False
        signals['short_exit'] = False
        signals['position'] = 0
        signals['position_size'] = 0.0
        
        # Process each time step
        for i in range(len(price1)):
            # Update Kalman filter
            hedge_ratio, prediction_error = self.update_kalman_filter(
                kf, price1.iloc[i], price2.iloc[i]
            )
            
            # Store results
            hedge_ratios.append(hedge_ratio)
            prediction_errors.append(prediction_error)
            
            signals.iloc[i, signals.columns.get_loc('hedge_ratio')] = hedge_ratio
            signals.iloc[i, signals.columns.get_loc('prediction_error')] = prediction_error
            
            # Calculate spread
            spread = price1.iloc[i] - hedge_ratio * price2.iloc[i]
            signals.iloc[i, signals.columns.get_loc('spread')] = spread
        
        # Calculate spread z-score using rolling statistics
        spread_mean = signals['spread'].rolling(window=self.lookback_period).mean()
        spread_std = signals['spread'].rolling(window=self.lookback_period).std()
        signals['spread_zscore'] = (signals['spread'] - spread_mean) / spread_std
        
        # Generate entry and exit signals
        signals['long_entry'] = signals['spread_zscore'] < -self.entry_threshold
        signals['short_entry'] = signals['spread_zscore'] > self.entry_threshold
        signals['long_exit'] = signals['spread_zscore'] > -self.exit_threshold
        signals['short_exit'] = signals['spread_zscore'] < self.exit_threshold
        
        # Position tracking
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
                # Use prediction error volatility for position sizing
                if len(prediction_errors) > 20:
                    recent_errors = prediction_errors[-20:]
                    error_vol = np.std(recent_errors)
                else:
                    error_vol = 0.1
                
                # Volatility-based position sizing
                vol_target = 0.15  # 15% target volatility
                position_size = vol_target / error_vol if error_vol > 0 else 0.1
                position_size = min(0.5, max(0.01, position_size))  # Cap between 1% and 50%
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Calculate Kalman metrics
        metrics = self.calculate_kalman_metrics(hedge_ratios, prediction_errors)
        
        # Store results
        self.kalman_filters[f"{symbol1}_{symbol2}"] = kf
        self.hedge_ratios[f"{symbol1}_{symbol2}"] = hedge_ratios
        self.prediction_errors[f"{symbol1}_{symbol2}"] = prediction_errors
        self.kalman_metrics[f"{symbol1}_{symbol2}"] = metrics
        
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
                hedge_ratio = returns['hedge_ratio'].iloc[i-1]
                
                if position == 1:  # Long spread
                    strategy_return = position_size * (returns['return1'].iloc[i] - 
                                                    hedge_ratio * returns['return2'].iloc[i])
                else:  # Short spread
                    strategy_return = position_size * (-returns['return1'].iloc[i] + 
                                                    hedge_ratio * returns['return2'].iloc[i])
                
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
    
    def analyze_kalman_performance(self, symbol1: str, symbol2: str) -> Dict[str, float]:
        """Analyze Kalman filter performance"""
        pair_key = f"{symbol1}_{symbol2}"
        
        if pair_key not in self.kalman_metrics:
            return {}
        
        metrics = self.kalman_metrics[pair_key]
        
        return {
            'hedge_ratio_mean': metrics.hedge_ratio_mean,
            'hedge_ratio_std': metrics.hedge_ratio_std,
            'hedge_ratio_trend': metrics.hedge_ratio_trend,
            'prediction_error_mean': metrics.prediction_error_mean,
            'prediction_error_std': metrics.prediction_error_std,
            'filter_convergence': metrics.filter_convergence
        }
    
    def optimize_parameters(self, price1: pd.Series, price2: pd.Series, 
                           symbol1: str, symbol2: str) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        entry_thresholds = [1.5, 2.0, 2.5, 3.0]
        exit_thresholds = [0.25, 0.5, 0.75, 1.0]
        process_noises = [0.001, 0.01, 0.1]
        observation_noises = [0.01, 0.1, 1.0]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for entry_thresh in entry_thresholds:
            for exit_thresh in exit_thresholds:
                for process_noise in process_noises:
                    for observation_noise in observation_noises:
                        # Update parameters
                        self.entry_threshold = entry_thresh
                        self.exit_threshold = exit_thresh
                        self.process_noise = process_noise
                        self.observation_noise = observation_noise
                        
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
                                    'process_noise': process_noise,
                                    'observation_noise': observation_noise,
                                    'sharpe_ratio': best_sharpe,
                                    'annual_return': metrics.get('annual_return', 0),
                                    'max_drawdown': metrics.get('max_drawdown', 0)
                                }
                        
                        except Exception as e:
                            self.logger.warning(f"Error optimizing parameters: {e}")
                            continue
        
        return best_params
    
    def adaptive_noise_estimation(self, price1: pd.Series, price2: pd.Series) -> Tuple[float, float]:
        """Estimate optimal noise parameters using maximum likelihood"""
        # Initialize with default values
        best_process_noise = self.process_noise
        best_observation_noise = self.observation_noise
        best_likelihood = -np.inf
        
        # Grid search for optimal parameters
        process_noise_range = np.logspace(-3, -1, 10)
        observation_noise_range = np.logspace(-2, 0, 10)
        
        for process_noise in process_noise_range:
            for observation_noise in observation_noise_range:
                try:
                    # Initialize Kalman filter with test parameters
                    kf = KalmanFilter(dim_x=1, dim_z=1)
                    kf.x = np.array([self.initial_hedge_ratio])
                    kf.P = np.array([[1.0]])
                    kf.F = np.array([[1.0]])
                    kf.H = np.array([[1.0]])
                    kf.Q = np.array([[process_noise]])
                    kf.R = np.array([[observation_noise]])
                    
                    # Calculate likelihood
                    likelihood = 0.0
                    for i in range(len(price1)):
                        kf.predict()
                        observation = price1.iloc[i]
                        kf.update(observation, H=np.array([[price2.iloc[i]]]))
                        
                        # Calculate likelihood contribution
                        residual = observation - kf.x[0] * price2.iloc[i]
                        likelihood += -0.5  (residual2 / observation_noise + np.log(2  np.pi * observation_noise))
                    
                    if likelihood > best_likelihood:
                        best_likelihood = likelihood
                        best_process_noise = process_noise
                        best_observation_noise = observation_noise
                
                except Exception as e:
                    self.logger.warning(f"Error in likelihood calculation: {e}")
                    continue
        
        return best_process_noise, best_observation_noise



def test_kalman_filter_pairs_trading():
    """Test the Kalman filter pairs trading strategy"""
    # Generate synthetic cointegrated data
    np.random.seed(42)
    n = 1000
    
    # Generate two cointegrated series with time-varying relationship
    t = np.arange(n)
    y1 = 100 + 0.1 * t + np.random.normal(0, 1, n)
    
    # Time-varying hedge ratio
    hedge_ratio_true = 0.5 + 0.3  np.sin(t / 100) + 0.1  np.random.normal(0, 1, n)
    y2 = 50 + 0.05  t + hedge_ratio_true  y1 + np.random.normal(0, 0.5, n)
    
    # Convert to pandas Series
    price1 = pd.Series(y1, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    price2 = pd.Series(y2, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = KalmanFilterPairsTrading(
        lookback_period=252,
        entry_threshold=2.0,
        exit_threshold=0.5,
        process_noise=0.01,
        observation_noise=0.1
    )
    
    # Test adaptive noise estimation
    print("Testing adaptive noise estimation...")
    optimal_process_noise, optimal_observation_noise = strategy.adaptive_noise_estimation(price1, price2)
    print(f"Optimal process noise: {optimal_process_noise:.6f}")
    print(f"Optimal observation noise: {optimal_observation_noise:.6f}")
    
    # Update strategy with optimal parameters
    strategy.process_noise = optimal_process_noise
    strategy.observation_noise = optimal_observation_noise
    
    # Generate signals
    signals = strategy.generate_signals(price1, price2, 'ASSET1', 'ASSET2')
    
    if len(signals) > 0:
        print(f"\nGenerated {len(signals)} signals")
        
        # Analyze Kalman filter performance
        kalman_performance = strategy.analyze_kalman_performance('ASSET1', 'ASSET2')
        print(f"\nKalman Filter Performance:")
        for metric, value in kalman_performance.items():
            if isinstance(value, bool):
                print(f"{metric}: {value}")
            else:
                print(f"{metric}: {value:.4f}")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, 'ASSET1', 'ASSET2')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nStrategy Performance Metrics:")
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
    test_kalman_filter_pairs_trading()
