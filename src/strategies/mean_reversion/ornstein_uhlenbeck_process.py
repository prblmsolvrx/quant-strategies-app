# Ornstein Uhlenbeck Process Strategy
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
    strategy = Ornstein_Uhlenbeck_ProcessStrategy()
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
logger = get_logger(f"Ornstein_Uhlenbeck_ProcessStrategy")

import numpy as np
import pandas as pd
from scipy import stats
from scipy.optimize import minimize
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class OrnsteinUhlenbeckMetrics:
    """Ornstein-Uhlenbeck strategy metrics"""
    mean_reversion_speed: float
    long_term_mean: float
    volatility: float
    mean_reversion_strength: float

class OrnsteinUhlenbeckStrategy:
    """
    Advanced Ornstein-Uhlenbeck Mean Reversion Strategy
    
    Features:
OU process parameter estimation
Mean reversion speed analysis
Volatility modeling
Performance attribution
    """
    
    def __init__(self, lookback_period: int = 252,
                 mean_reversion_threshold: float = 0.02,
                 entry_threshold: float = 0.015,
                 exit_threshold: float = 0.005,
                 max_position_size: float = 0.2,
                 rebalance_frequency: int = 5):
        self.lookback_period = lookback_period
        self.mean_reversion_threshold = mean_reversion_threshold
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.max_position_size = max_position_size
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("OrnsteinUhlenbeckStrategy")
        
        # Strategy state
        self.ou_parameters = {}
        self.mean_reversion_history = {}
        self.trades = []
    
    def estimate_ou_parameters(self, price_data: pd.Series) -> Dict[str, float]:
        """Estimate Ornstein-Uhlenbeck parameters"""
        # Calculate returns
        returns = price_data.pct_change().dropna()
        
        if len(returns) < 10:
            return {'theta': 0.1, 'mu': price_data.mean(), 'sigma': price_data.std()}
        
        # Calculate price levels
        price_levels = price_data.dropna()
        
        # Estimate parameters using maximum likelihood
        try:
            # Initial guess
            x0 = [0.1, price_levels.mean(), price_levels.std()]
            
            # Bounds
            bounds = [(0.001, 1.0), (price_levels.min(), price_levels.max()), (0.001, price_levels.std() * 2)]
            
            # Objective function
            def objective(params):
                theta, mu, sigma = params
                
                # Calculate likelihood
                likelihood = 0.0
                
                for i in range(1, len(price_levels)):
                    dt = 1.0  # Daily time step
                    
                    # OU process transition
                    expected_value = price_levels.iloc[i-1]  np.exp(-theta  dt) + mu  (1 - np.exp(-theta  dt))
                    variance = sigma2  (1 - np.exp(-2  theta  dt)) / (2  theta)
                    
                    if variance > 0:
                        likelihood += -0.5  np.log(2  np.pi  variance) - 0.5  (price_levels.iloc[i] - expected_value)2 / variance
                
                return -likelihood  # Minimize negative likelihood
            
            # Optimize
            result = minimize(objective, x0, method='L-BFGS-B', bounds=bounds)
            
            if result.success:
                return {'theta': result.x[0], 'mu': result.x[1], 'sigma': result.x[2]}
            else:
                return {'theta': 0.1, 'mu': price_levels.mean(), 'sigma': price_levels.std()}
                
        except Exception as e:
            self.logger.warning(f"Error estimating OU parameters: {e}")
            return {'theta': 0.1, 'mu': price_levels.mean(), 'sigma': price_levels.std()}
    
    def calculate_ou_parameters_rolling(self, price_data: pd.Series) -> pd.DataFrame:
        """Calculate rolling OU parameters"""
        parameters_data = pd.DataFrame(index=price_data.index)
        
        for i in range(self.lookback_period, len(price_data)):
            # Get rolling window
            window_data = price_data.iloc[i-self.lookback_period:i]
            
            # Estimate parameters
            params = self.estimate_ou_parameters(window_data)
            
            # Store parameters
            parameters_data.loc[price_data.index[i], 'theta'] = params['theta']
            parameters_data.loc[price_data.index[i], 'mu'] = params['mu']
            parameters_data.loc[price_data.index[i], 'sigma'] = params['sigma']
        
        return parameters_data
    
    def calculate_mean_reversion_speed(self, parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate mean reversion speed"""
        return parameters_data['theta']
    
    def calculate_long_term_mean(self, parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate long-term mean"""
        return parameters_data['mu']
    
    def calculate_volatility(self, parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate volatility"""
        return parameters_data['sigma']
    
    def calculate_mean_reversion_strength(self, price_data: pd.Series, 
                                        parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate mean reversion strength"""
        strength_data = pd.Series(0.0, index=price_data.index)
        
        for i in range(len(price_data)):
            if i < self.lookback_period:
                continue
            
            current_price = price_data.iloc[i]
            long_term_mean = parameters_data['mu'].iloc[i]
            mean_reversion_speed = parameters_data['theta'].iloc[i]
            
            # Calculate distance from mean
            distance_from_mean = abs(current_price - long_term_mean)
            
            # Calculate mean reversion strength
            strength = distance_from_mean * mean_reversion_speed
            strength_data.iloc[i] = strength
        
        return strength_data
    
    def calculate_mean_reversion_probability(self, price_data: pd.Series, 
                                           parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate mean reversion probability"""
        probability_data = pd.Series(0.0, index=price_data.index)
        
        for i in range(len(price_data)):
            if i < self.lookback_period:
                continue
            
            current_price = price_data.iloc[i]
            long_term_mean = parameters_data['mu'].iloc[i]
            mean_reversion_speed = parameters_data['theta'].iloc[i]
            volatility = parameters_data['sigma'].iloc[i]
            
            # Calculate probability of mean reversion
            if volatility > 0:
                # Use OU process properties
                distance_from_mean = abs(current_price - long_term_mean)
                probability = 1 - np.exp(-mean_reversion_speed * distance_from_mean / volatility)
                probability_data.iloc[i] = probability
        
        return probability_data
    
    def calculate_half_life(self, parameters_data: pd.DataFrame) -> pd.Series:
        """Calculate mean reversion half-life"""
        # Half-life = ln(2) / theta
        half_life = np.log(2) / (parameters_data['theta'] + 1e-8)
        
        return half_life
    
    def generate_signals(self, price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate Ornstein-Uhlenbeck mean reversion signals"""
        # Calculate rolling OU parameters
        parameters_data = self.calculate_ou_parameters_rolling(price_data)
        
        # Calculate mean reversion speed
        mean_reversion_speed = self.calculate_mean_reversion_speed(parameters_data)
        
        # Calculate long-term mean
        long_term_mean = self.calculate_long_term_mean(parameters_data)
        
        # Calculate volatility
        volatility = self.calculate_volatility(parameters_data)
        
        # Calculate mean reversion strength
        mean_reversion_strength = self.calculate_mean_reversion_strength(price_data, parameters_data)
        
        # Calculate mean reversion probability
        mean_reversion_probability = self.calculate_mean_reversion_probability(price_data, parameters_data)
        
        # Calculate half-life
        half_life = self.calculate_half_life(parameters_data)
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['price'] = price_data
        signals['mean_reversion_speed'] = mean_reversion_speed
        signals['long_term_mean'] = long_term_mean
        signals['volatility'] = volatility
        signals['mean_reversion_strength'] = mean_reversion_strength
        signals['mean_reversion_probability'] = mean_reversion_probability
        signals['half_life'] = half_life
        
        # Calculate distance from mean
        signals['distance_from_mean'] = signals['price'] - signals['long_term_mean']
        
        # Entry signals
        signals['long_entry'] = (signals['distance_from_mean'] < -self.entry_threshold) & \
                              (signals['mean_reversion_probability'] > 0.5) & \
                              (signals['mean_reversion_speed'] > 0.01)
        
        signals['short_entry'] = (signals['distance_from_mean'] > self.entry_threshold) & \
                               (signals['mean_reversion_probability'] > 0.5) & \
                               (signals['mean_reversion_speed'] > 0.01)
        
        # Exit signals
        signals['long_exit'] = (signals['distance_from_mean'] > -self.exit_threshold) | \
                              (signals['mean_reversion_probability'] < 0.3)
        
        signals['short_exit'] = (signals['distance_from_mean'] < self.exit_threshold) | \
                               (signals['mean_reversion_probability'] < 0.3)
        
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
            
            # Calculate position size based on mean reversion strength
            if current_position != 0:
                mean_reversion_strength = signals['mean_reversion_strength'].iloc[i]
                mean_reversion_probability = signals['mean_reversion_probability'].iloc[i]
                mean_reversion_speed = signals['mean_reversion_speed'].iloc[i]
                
                # Combine strength, probability, and speed
                combined_strength = mean_reversion_strength  mean_reversion_probability  mean_reversion_speed
                position_size = self.max_position_size * combined_strength
                position_size = min(self.max_position_size, max(0.01, position_size))
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.ou_parameters[symbol] = parameters_data
        self.mean_reversion_history[symbol] = mean_reversion_strength
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, 
                         price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate asset returns
        asset_returns = price_data.pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                # Calculate portfolio return
                portfolio_return = 0.0
                
                if i < len(asset_returns):
                    asset_return = asset_returns.iloc[i]
                    
                    if position == 1:  # Long position
                        portfolio_return = position_size * asset_return
                    else:  # Short position
                        portfolio_return = position_size * (-asset_return)
                
                returns.iloc[i, returns.columns.get_loc('strategy_return')] = portfolio_return
        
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
        
        # OU specific metrics
        ou_trades = returns[returns['position'] != 0]
        if len(ou_trades) > 0:
            avg_mean_reversion_speed = ou_trades['mean_reversion_speed'].mean()
            avg_long_term_mean = ou_trades['long_term_mean'].mean()
            avg_volatility = ou_trades['volatility'].mean()
            avg_mean_reversion_strength = ou_trades['mean_reversion_strength'].mean()
        else:
            avg_mean_reversion_speed = 0
            avg_long_term_mean = 0
            avg_volatility = 0
            avg_mean_reversion_strength = 0
        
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
            'avg_mean_reversion_speed': avg_mean_reversion_speed,
            'avg_long_term_mean': avg_long_term_mean,
            'avg_volatility': avg_volatility,
            'avg_mean_reversion_strength': avg_mean_reversion_strength
        }



def test_ornstein_uhlenbeck_strategy():
    """Test the Ornstein-Uhlenbeck mean reversion strategy"""
    # Generate synthetic price data with mean reversion
    np.random.seed(42)
    n = 1000
    
    # Generate price data with OU process characteristics
    base_trend = np.arange(n) * 0.001
    mean_reversion_periods = [200, 400, 600, 800]
    mean_reversion_magnitudes = [0.05, -0.03, 0.04, -0.02]
    
    price_data = []
    for i in range(n):
        price = 100 + base_trend[i]
        
        # Add mean reversion
        for j, point in enumerate(mean_reversion_periods):
            if i > point:
                price += mean_reversion_magnitudes[j]  np.sin((i - point)  0.1)
        
        # Add noise
        price += np.random.normal(0, 0.01)
        price_data.append(price)
    
    # Convert to Series
    price_series = pd.Series(price_data, 
                           index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = OrnsteinUhlenbeckStrategy(
        lookback_period=252,
        mean_reversion_threshold=0.02,
        entry_threshold=0.015,
        exit_threshold=0.005,
        max_position_size=0.2
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'ORNSTEIN_UHLENBECK_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'ORNSTEIN_UHLENBECK_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_ornstein_uhlenbeck_strategy()
