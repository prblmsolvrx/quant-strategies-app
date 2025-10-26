# Strategy implementation

Inventory management optimizes position sizing and risk:

Inventory Risk: R = γ × I² × σ²

Optimal Inventory: I* = argmin(R + C)

Trading Rules:
Monitor inventory levels
Adjust quotes based on inventory
Hedge excess inventory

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
class InventoryManagementMetrics:
    """Inventory management strategy metrics"""
    inventory_level: float
    inventory_risk: float
    hedge_ratio: float
    risk_adjusted_return: float

class InventoryManagementMMStrategy:
    """
    Advanced Inventory Management Market Making Strategy
    
    Features:
Dynamic inventory management
Risk-based position sizing
Hedging strategies
Performance attribution
    """
    
    def __init__(self, max_inventory: float = 1000,
                 risk_aversion: float = 0.5,
                 hedge_threshold: float = 0.8,
                 volatility_window: int = 252,
                 max_position_size: float = 0.2,
                 rebalance_frequency: int = 1):
        self.max_inventory = max_inventory
        self.risk_aversion = risk_aversion
        self.hedge_threshold = hedge_threshold
        self.volatility_window = volatility_window
        self.max_position_size = max_position_size
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("InventoryManagementMMStrategy")
        
        # Strategy state
        self.current_inventory = 0
        self.inventory_history = {}
        self.risk_history = {}
        self.trades = []
    
    def calculate_volatility(self, price_data: pd.Series) -> pd.Series:
        """Calculate volatility"""
        returns = price_data.pct_change().dropna()
        volatility = returns.rolling(window=self.volatility_window).std() * np.sqrt(252)
        
        return volatility
    
    def calculate_inventory_risk(self, inventory: float, 
                                volatility: pd.Series) -> pd.Series:
        """Calculate inventory risk"""
        # Inventory risk = risk_aversion  inventory^2  volatility^2
        inventory_risk = self.risk_aversion  inventory2  volatility2
        
        return inventory_risk
    
    def calculate_optimal_inventory(self, volatility: pd.Series, 
                                   expected_return: pd.Series) -> pd.Series:
        """Calculate optimal inventory level"""
        # Optimal inventory = expected_return / (2  risk_aversion  volatility^2)
        optimal_inventory = expected_return / (2  self.risk_aversion  volatility2 + 1e-8)
        
        # Clip to max inventory
        optimal_inventory = np.clip(optimal_inventory, -self.max_inventory, self.max_inventory)
        
        return optimal_inventory
    
    def calculate_hedge_ratio(self, inventory: float, 
                             max_inventory: float) -> float:
        """Calculate hedge ratio"""
        # Hedge ratio =  / max_inventory
        hedge_ratio = abs(inventory) / max_inventory
        
        return hedge_ratio
    
    def calculate_inventory_cost(self, inventory: float, 
                               volatility: pd.Series) -> pd.Series:
        """Calculate inventory holding cost"""
        # Inventory cost = inventory * volatility
        inventory_cost = abs(inventory) * volatility
        
        return inventory_cost
    
    def calculate_rebalancing_signal(self, current_inventory: float, 
                                   optimal_inventory: pd.Series) -> pd.Series:
        """Calculate rebalancing signal"""
        # Rebalancing signal = optimal_inventory - current_inventory
        rebalancing_signal = optimal_inventory - current_inventory
        
        return rebalancing_signal
    
    def calculate_inventory_utilization(self, inventory: float, 
                                      max_inventory: float) -> float:
        """Calculate inventory utilization"""
        # Inventory utilization =  / max_inventory
        utilization = abs(inventory) / max_inventory
        
        return utilization
    
    def calculate_risk_adjusted_return(self, expected_return: pd.Series, 
                                     inventory_risk: pd.Series) -> pd.Series:
        """Calculate risk-adjusted return"""
        # Risk-adjusted return = expected_return / inventory_risk
        risk_adjusted_return = expected_return / (inventory_risk + 1e-8)
        
        return risk_adjusted_return
    
    def generate_signals(self, price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate inventory management signals"""
        # Calculate volatility
        volatility = self.calculate_volatility(price_data)
        
        # Calculate expected return (simplified)
        expected_return = pd.Series(0.001, index=price_data.index)  # 0.1% daily return
        
        # Calculate optimal inventory
        optimal_inventory = self.calculate_optimal_inventory(volatility, expected_return)
        
        # Calculate inventory risk
        inventory_risk = self.calculate_inventory_risk(self.current_inventory, volatility)
        
        # Calculate hedge ratio
        hedge_ratio = self.calculate_hedge_ratio(self.current_inventory, self.max_inventory)
        
        # Calculate inventory cost
        inventory_cost = self.calculate_inventory_cost(self.current_inventory, volatility)
        
        # Calculate rebalancing signal
        rebalancing_signal = self.calculate_rebalancing_signal(self.current_inventory, optimal_inventory)
        
        # Calculate inventory utilization
        inventory_utilization = self.calculate_inventory_utilization(self.current_inventory, self.max_inventory)
        
        # Calculate risk-adjusted return
        risk_adjusted_return = self.calculate_risk_adjusted_return(expected_return, inventory_risk)
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['price'] = price_data
        signals['volatility'] = volatility
        signals['expected_return'] = expected_return
        signals['optimal_inventory'] = optimal_inventory
        signals['inventory_risk'] = inventory_risk
        signals['hedge_ratio'] = hedge_ratio
        signals['inventory_cost'] = inventory_cost
        signals['rebalancing_signal'] = rebalancing_signal
        signals['inventory_utilization'] = inventory_utilization
        signals['risk_adjusted_return'] = risk_adjusted_return
        
        # Entry signals (based on rebalancing)
        signals['long_entry'] = signals['rebalancing_signal'] > 0
        signals['short_entry'] = signals['rebalancing_signal'] < 0
        
        # Exit signals (based on inventory limits)
        signals['long_exit'] = self.current_inventory > self.max_inventory * self.hedge_threshold
        signals['short_exit'] = self.current_inventory < -self.max_inventory * self.hedge_threshold
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        signals['inventory'] = self.current_inventory
        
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
            
            # Calculate position size based on rebalancing signal
            if current_position != 0:
                rebalancing_signal = signals['rebalancing_signal'].iloc[i]
                position_size = abs(rebalancing_signal) * self.max_position_size
                position_size = min(self.max_position_size, max(0.01, position_size))
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
            
            # Update inventory
            if current_position != 0:
                if current_position == 1:
                    self.current_inventory += 1
                else:
                    self.current_inventory -= 1
            
            # Keep inventory within limits
            self.current_inventory = np.clip(self.current_inventory, -self.max_inventory, self.max_inventory)
            
            signals.iloc[i, signals.columns.get_loc('inventory')] = self.current_inventory
        
        # Store results
        self.inventory_history[symbol] = pd.Series(signals['inventory'])
        self.risk_history[symbol] = inventory_risk
        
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
        
        # Inventory management specific metrics
        inventory_trades = returns[returns['position'] != 0]
        if len(inventory_trades) > 0:
            avg_inventory_level = inventory_trades['inventory'].mean()
            avg_inventory_risk = inventory_trades['inventory_risk'].mean()
            avg_hedge_ratio = inventory_trades['hedge_ratio'].mean()
            avg_risk_adjusted_return = inventory_trades['risk_adjusted_return'].mean()
        else:
            avg_inventory_level = 0
            avg_inventory_risk = 0
            avg_hedge_ratio = 0
            avg_risk_adjusted_return = 0
        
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
            'avg_inventory_level': avg_inventory_level,
            'avg_inventory_risk': avg_inventory_risk,
            'avg_hedge_ratio': avg_hedge_ratio,
            'avg_risk_adjusted_return': avg_risk_adjusted_return
        }



def test_inventory_management_mm_strategy():
    """Test the inventory management market making strategy"""
    # Generate synthetic price data
    np.random.seed(42)
    n = 1000
    
    # Generate price data with volatility
    base_trend = np.arange(n) * 0.001
    volatility_periods = [200, 400, 600, 800]
    volatility_magnitudes = [0.02, 0.03, 0.025, 0.015]
    
    price_data = []
    for i in range(n):
        price = 100 + base_trend[i]
        
        # Add volatility
        for j, point in enumerate(volatility_periods):
            if i > point:
                price += volatility_magnitudes[j] * np.random.normal(0, 1)
        
        # Add noise
        price += np.random.normal(0, 0.01)
        price_data.append(price)
    
    # Convert to Series
    price_series = pd.Series(price_data, 
                           index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = InventoryManagementMMStrategy(
        max_inventory=1000,
        risk_aversion=0.5,
        hedge_threshold=0.8,
        volatility_window=252,
        max_position_size=0.2
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'INVENTORY_MGMT_MM_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'INVENTORY_MGMT_MM_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_inventory_management_mm_strategy()
