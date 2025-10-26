# Strategy implementation

HFT market making exploits microsecond-level price movements:

Latency Model: L = L_network + L_processing + L_exchange

Profit per Trade: P = (S/2) × Q - C

Trading Rules:
Ultra-fast order placement
Microsecond execution
Latency arbitrage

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
class HFTMarketMakingMetrics:
    """HFT market making metrics"""
    latency: float
    spread_capture: float
    execution_speed: float
    profit_per_trade: float

class HFTMarketMakingStrategy:
    """
    Advanced High-Frequency Market Making Strategy
    
    Features:
Ultra-low latency execution
Microsecond-level timing
Spread capture optimization
Performance attribution
    """
    
    def __init__(self, latency_threshold: float = 0.001,  # 1ms
                 spread_threshold: float = 0.0001,  # 0.01%
                 max_position_size: float = 1000,
                 rebalance_frequency: int = 1):
        self.latency_threshold = latency_threshold
        self.spread_threshold = spread_threshold
        self.max_position_size = max_position_size
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("HFTMarketMakingStrategy")
        
        # Strategy state
        self.current_latency = 0.0
        self.spread_history = {}
        self.execution_history = {}
        self.trades = []
    
    def calculate_latency(self, timestamp: pd.Timestamp) -> float:
        """Calculate current latency"""
        # Simulate latency calculation
        base_latency = 0.0001  # 0.1ms base
        network_latency = np.random.exponential(0.0002)  # Network delay
        processing_latency = np.random.exponential(0.0001)  # Processing delay
        exchange_latency = np.random.exponential(0.0001)  # Exchange delay
        
        total_latency = base_latency + network_latency + processing_latency + exchange_latency
        
        return total_latency
    
    def calculate_spread(self, bid_price: float, ask_price: float) -> float:
        """Calculate current spread"""
        if ask_price > bid_price:
            return ask_price - bid_price
        return 0.0
    
    def calculate_spread_capture(self, spread: float, execution_speed: float) -> float:
        """Calculate spread capture efficiency"""
        # Higher execution speed = better spread capture
        capture_efficiency = min(1.0, execution_speed / self.latency_threshold)
        return spread * capture_efficiency
    
    def calculate_execution_speed(self, latency: float) -> float:
        """Calculate execution speed"""
        # Execution speed = 1 / latency
        return 1.0 / (latency + 1e-8)
    
    def calculate_profit_per_trade(self, spread_capture: float, 
                                  trade_size: float, costs: float) -> float:
        """Calculate profit per trade"""
        gross_profit = spread_capture * trade_size
        net_profit = gross_profit - costs
        return net_profit
    
    def calculate_market_impact(self, trade_size: float, 
                               liquidity: float) -> float:
        """Calculate market impact"""
        # Market impact = trade_size / liquidity
        return trade_size / (liquidity + 1e-8)
    
    def calculate_inventory_risk(self, inventory: float, 
                                volatility: float) -> float:
        """Calculate inventory risk"""
        # Inventory risk = inventory^2 * volatility
        return inventory2 * volatility
    
    def generate_signals(self, price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate HFT market making signals"""
        # Calculate bid and ask prices (simplified)
        bid_prices = price_data * (1 - 0.0001)  # 0.01% spread
        ask_prices = price_data * (1 + 0.0001)
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['price'] = price_data
        signals['bid_price'] = bid_prices
        signals['ask_price'] = ask_prices
        
        # Calculate metrics for each timestamp
        latency_values = []
        spread_values = []
        execution_speed_values = []
        spread_capture_values = []
        profit_per_trade_values = []
        
        for i in range(len(price_data)):
            # Calculate latency
            latency = self.calculate_latency(price_data.index[i])
            latency_values.append(latency)
            
            # Calculate spread
            spread = self.calculate_spread(bid_prices.iloc[i], ask_prices.iloc[i])
            spread_values.append(spread)
            
            # Calculate execution speed
            execution_speed = self.calculate_execution_speed(latency)
            execution_speed_values.append(execution_speed)
            
            # Calculate spread capture
            spread_capture = self.calculate_spread_capture(spread, execution_speed)
            spread_capture_values.append(spread_capture)
            
            # Calculate profit per trade
            trade_size = self.max_position_size
            costs = 0.001  # $0.001 per trade
            profit_per_trade = self.calculate_profit_per_trade(spread_capture, trade_size, costs)
            profit_per_trade_values.append(profit_per_trade)
        
        signals['latency'] = latency_values
        signals['spread'] = spread_values
        signals['execution_speed'] = execution_speed_values
        signals['spread_capture'] = spread_capture_values
        signals['profit_per_trade'] = profit_per_trade_values
        
        # Entry signals (HFT is always active)
        signals['long_entry'] = signals['latency'] < self.latency_threshold
        signals['short_entry'] = signals['latency'] < self.latency_threshold
        
        # Exit signals (based on latency)
        signals['long_exit'] = signals['latency'] > self.latency_threshold
        signals['short_exit'] = signals['latency'] > self.latency_threshold
        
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
            
            # Calculate position size based on execution speed
            if current_position != 0:
                execution_speed = signals['execution_speed'].iloc[i]
                position_size = self.max_position_size * execution_speed
                position_size = min(self.max_position_size, max(1, position_size))
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.spread_history[symbol] = pd.Series(spread_values, index=price_data.index)
        self.execution_history[symbol] = pd.Series(execution_speed_values, index=price_data.index)
        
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
        
        # HFT specific metrics
        hft_trades = returns[returns['position'] != 0]
        if len(hft_trades) > 0:
            avg_latency = hft_trades['latency'].mean()
            avg_spread_capture = hft_trades['spread_capture'].mean()
            avg_execution_speed = hft_trades['execution_speed'].mean()
            avg_profit_per_trade = hft_trades['profit_per_trade'].mean()
        else:
            avg_latency = 0
            avg_spread_capture = 0
            avg_execution_speed = 0
            avg_profit_per_trade = 0
        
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
            'avg_latency': avg_latency,
            'avg_spread_capture': avg_spread_capture,
            'avg_execution_speed': avg_execution_speed,
            'avg_profit_per_trade': avg_profit_per_trade
        }



def test_hft_market_making_strategy():
    """Test the HFT market making strategy"""
    # Generate synthetic price data
    np.random.seed(42)
    n = 1000
    
    # Generate price data with high-frequency movements
    base_trend = np.arange(n) * 0.001
    hft_noise = np.random.normal(0, 0.0001, n)  # Very small movements
    
    price_data = []
    for i in range(n):
        price = 100 + base_trend[i] + hft_noise[i]
        price_data.append(price)
    
    # Convert to Series
    price_series = pd.Series(price_data, 
                           index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = HFTMarketMakingStrategy(
        latency_threshold=0.001,
        spread_threshold=0.0001,
        max_position_size=1000
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'HFT_MM_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'HFT_MM_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_hft_market_making_strategy()
