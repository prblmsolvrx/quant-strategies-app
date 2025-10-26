# Strategy implementation

The Garman-Klass model optimizes bid-ask spreads based on inventory risk:

Optimal Spread: S* = 2σ√(2/π) × √(T) × √(λ)

Inventory Risk: λ = γ × I²

Trading Rules:
Adjust spreads based on inventory
Manage risk through position limits
Optimize for profit vs. risk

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
class GarmanKlassMetrics:
    """Garman-Klass market making metrics"""
    optimal_spread: float
    inventory_risk: float
    profit_margin: float
    risk_adjusted_return: float

class GarmanKlassMarketMakingStrategy:
    """
    Advanced Garman-Klass Market Making Strategy
    
    Features:
Optimal spread calculation
Inventory risk management
Dynamic position sizing
Performance attribution
    """
    
    def __init__(self, volatility_window: int = 252,
                 risk_aversion: float = 0.5,
                 inventory_limit: float = 1000,
                 spread_multiplier: float = 1.0,
                 max_position_size: float = 0.2,
                 rebalance_frequency: int = 1):
        self.volatility_window = volatility_window
        self.risk_aversion = risk_aversion
        self.inventory_limit = inventory_limit
        self.spread_multiplier = spread_multiplier
        self.max_position_size = max_position_size
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("GarmanKlassMarketMakingStrategy")
        
        # Strategy state
        self.inventory = 0
        self.spread_history = {}
        self.profit_history = {}
        self.trades = []
    
    def calculate_volatility(self, price_data: pd.Series) -> pd.Series:
        """Calculate volatility"""
        returns = price_data.pct_change().dropna()
        volatility = returns.rolling(window=self.volatility_window).std() * np.sqrt(252)
        
        return volatility
    
    def calculate_optimal_spread(self, volatility: pd.Series, 
                               inventory: float, time_horizon: float = 1.0) -> pd.Series:
        """Calculate optimal spread using Garman-Klass model"""
        # Calculate inventory risk
        inventory_risk = self.risk_aversion  inventory*2
        
        # Calculate optimal spread
        optimal_spread = 2  volatility  np.sqrt(2 / np.pi)  np.sqrt(time_horizon)  np.sqrt(inventory_risk)
        
        return optimal_spread
    
    def calculate_inventory_risk(self, inventory: float) -> float:
        """Calculate inventory risk"""
        return self.risk_aversion  inventory*2
    
    def calculate_profit_margin(self, spread: pd.Series, 
                               volatility: pd.Series) -> pd.Series:
        """Calculate profit margin"""
        # Profit margin = spread - volatility cost
        profit_margin = spread - volatility
        
        return profit_margin
    
    def calculate_risk_adjusted_return(self, profit_margin: pd.Series, 
                                     volatility: pd.Series) -> pd.Series:
        """Calculate risk-adjusted return"""
        # Risk-adjusted return = profit margin / volatility
        risk_adjusted_return = profit_margin / (volatility + 1e-8)
        
        return risk_adjusted_return
    
    def calculate_position_sizing(self, volatility: pd.Series, 
                                 inventory: float) -> pd.Series:
        """Calculate position sizing"""
        # Position size based on volatility and inventory
        base_size = self.max_position_size
        
        # Adjust for volatility
        volatility_adjustment = 1 / (volatility + 1e-8)
        volatility_adjustment = np.clip(volatility_adjustment, 0.1, 2.0)
        
        # Adjust for inventory
        inventory_adjustment = 1 - abs(inventory) / self.inventory_limit
        inventory_adjustment = np.clip(inventory_adjustment, 0.1, 1.0)
        
        # Calculate final position size
        position_size = base_size  volatility_adjustment  inventory_adjustment
        
        return position_size
    
    def calculate_bid_ask_prices(self, mid_price: pd.Series, 
                                optimal_spread: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """Calculate bid and ask prices"""
        # Calculate bid and ask prices
        bid_price = mid_price - optimal_spread / 2
        ask_price = mid_price + optimal_spread / 2
        
        return bid_price, ask_price
    
    def calculate_market_impact(self, order_size: float, 
                               volatility: pd.Series) -> pd.Series:
        """Calculate market impact"""
        # Market impact = order_size * volatility
        market_impact = order_size * volatility
        
        return market_impact
    
    def calculate_liquidity_cost(self, order_size: float, 
                                spread: pd.Series) -> pd.Series:
        """Calculate liquidity cost"""
        # Liquidity cost = order_size * spread / 2
        liquidity_cost = order_size * spread / 2
        
        return liquidity_cost
    
    def generate_signals(self, price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate Garman-Klass market making signals"""
        # Calculate volatility
        volatility = self.calculate_volatility(price_data)
        
        # Calculate optimal spread
        optimal_spread = self.calculate_optimal_spread(volatility, self.inventory)
        
        # Calculate inventory risk
        inventory_risk = self.calculate_inventory_risk(self.inventory)
        
        # Calculate profit margin
        profit_margin = self.calculate_profit_margin(optimal_spread, volatility)
        
        # Calculate risk-adjusted return
        risk_adjusted_return = self.calculate_risk_adjusted_return(profit_margin, volatility)
        
        # Calculate position sizing
        position_size = self.calculate_position_sizing(volatility, self.inventory)
        
        # Calculate bid and ask prices
        bid_price, ask_price = self.calculate_bid_ask_prices(price_data, optimal_spread)
        
        # Calculate market impact
        market_impact = self.calculate_market_impact(position_size, volatility)
        
        # Calculate liquidity cost
        liquidity_cost = self.calculate_liquidity_cost(position_size, optimal_spread)
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['price'] = price_data
        signals['volatility'] = volatility
        signals['optimal_spread'] = optimal_spread
        signals['inventory_risk'] = inventory_risk
        signals['profit_margin'] = profit_margin
        signals['risk_adjusted_return'] = risk_adjusted_return
        signals['position_size'] = position_size
        signals['bid_price'] = bid_price
        signals['ask_price'] = ask_price
        signals['market_impact'] = market_impact
        signals['liquidity_cost'] = liquidity_cost
        
        # Entry signals (market making is always active)
        signals['long_entry'] = True  # Always ready to buy
        signals['short_entry'] = True  # Always ready to sell
        
        # Exit signals (based on inventory limits)
        signals['long_exit'] = self.inventory > self.inventory_limit
        signals['short_exit'] = self.inventory < -self.inventory_limit
        
        # Position tracking
        signals['position'] = 0
        signals['inventory'] = self.inventory
        
        # Update inventory (simplified)
        for i in range(len(signals)):
            # Random inventory changes for simulation
            if np.random.random() < 0.1:  # 10% chance of inventory change
                if np.random.random() < 0.5:
                    self.inventory += 1  # Buy order filled
                else:
                    self.inventory -= 1  # Sell order filled
            
            # Keep inventory within limits
            self.inventory = np.clip(self.inventory, -self.inventory_limit, self.inventory_limit)
            
            signals.iloc[i, signals.columns.get_loc('inventory')] = self.inventory
        
        # Store results
        self.spread_history[symbol] = optimal_spread
        self.profit_history[symbol] = profit_margin
        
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
        
        # Garman-Klass specific metrics
        gk_trades = returns[returns['position'] != 0]
        if len(gk_trades) > 0:
            avg_optimal_spread = gk_trades['optimal_spread'].mean()
            avg_inventory_risk = gk_trades['inventory_risk'].mean()
            avg_profit_margin = gk_trades['profit_margin'].mean()
            avg_risk_adjusted_return = gk_trades['risk_adjusted_return'].mean()
        else:
            avg_optimal_spread = 0
            avg_inventory_risk = 0
            avg_profit_margin = 0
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
            'avg_optimal_spread': avg_optimal_spread,
            'avg_inventory_risk': avg_inventory_risk,
            'avg_profit_margin': avg_profit_margin,
            'avg_risk_adjusted_return': avg_risk_adjusted_return
        }



def test_garman_klass_market_making_strategy():
    """Test the Garman-Klass market making strategy"""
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
    strategy = GarmanKlassMarketMakingStrategy(
        volatility_window=252,
        risk_aversion=0.5,
        inventory_limit=1000,
        spread_multiplier=1.0,
        max_position_size=0.2
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'GARMAN_KLASS_MM_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'GARMAN_KLASS_MM_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_garman_klass_market_making_strategy()
