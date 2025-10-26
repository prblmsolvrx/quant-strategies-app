# Strategy implementation

Two-sided quoting provides both bid and ask prices simultaneously:

Bid Price: P_bid = P_mid - S/2

Ask Price: P_ask = P_mid + S/2

Spread: S = 2 × σ × √(T) × √(λ)

Trading Rules:
Always quote both sides
Adjust spreads dynamically
Manage inventory risk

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
class TwoSidedQuotingMetrics:
    """Two-sided quoting strategy metrics"""
    bid_ask_spread: float
    quote_imbalance: float
    inventory_risk: float
    profit_margin: float

class TwoSidedQuotingStrategy:
    """
    Advanced Two-Sided Quoting Strategy
    
    Features:
Simultaneous bid/ask quoting
Dynamic spread adjustment
Inventory management
Performance attribution
    """
    
    def __init__(self, spread_multiplier: float = 2.0,
                 inventory_limit: float = 1000,
                 volatility_window: int = 252,
                 max_position_size: float = 0.2,
                 rebalance_frequency: int = 1):
        self.spread_multiplier = spread_multiplier
        self.inventory_limit = inventory_limit
        self.volatility_window = volatility_window
        self.max_position_size = max_position_size
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("TwoSidedQuotingStrategy")
        
        # Strategy state
        self.inventory = 0
        self.bid_quotes = {}
        self.ask_quotes = {}
        self.trades = []
    
    def calculate_volatility(self, price_data: pd.Series) -> pd.Series:
        """Calculate volatility"""
        returns = price_data.pct_change().dropna()
        volatility = returns.rolling(window=self.volatility_window).std() * np.sqrt(252)
        
        return volatility
    
    def calculate_optimal_spread(self, volatility: pd.Series, 
                               inventory: float) -> pd.Series:
        """Calculate optimal spread"""
        # Base spread = volatility * spread_multiplier
        base_spread = volatility * self.spread_multiplier
        
        # Adjust for inventory
        inventory_adjustment = 1 + abs(inventory) / self.inventory_limit
        adjusted_spread = base_spread * inventory_adjustment
        
        return adjusted_spread
    
    def calculate_bid_ask_prices(self, mid_price: pd.Series, 
                                spread: pd.Series) -> Tuple[pd.Series, pd.Series]:
        """Calculate bid and ask prices"""
        bid_price = mid_price - spread / 2
        ask_price = mid_price + spread / 2
        
        return bid_price, ask_price
    
    def calculate_quote_imbalance(self, bid_volume: pd.Series, 
                                 ask_volume: pd.Series) -> pd.Series:
        """Calculate quote imbalance"""
        total_volume = bid_volume + ask_volume
        imbalance = (bid_volume - ask_volume) / (total_volume + 1e-8)
        
        return imbalance
    
    def calculate_inventory_risk(self, inventory: float, 
                                volatility: pd.Series) -> pd.Series:
        """Calculate inventory risk"""
        # Inventory risk = inventory^2 * volatility
        inventory_risk = inventory2 * volatility
        
        return inventory_risk
    
    def calculate_profit_margin(self, spread: pd.Series, 
                               costs: pd.Series) -> pd.Series:
        """Calculate profit margin"""
        profit_margin = spread - costs
        
        return profit_margin
    
    def calculate_quote_quality(self, spread: pd.Series, 
                               volatility: pd.Series) -> pd.Series:
        """Calculate quote quality"""
        # Quote quality = spread / volatility
        quote_quality = spread / (volatility + 1e-8)
        
        return quote_quality
    
    def calculate_market_impact(self, order_size: float, 
                               liquidity: pd.Series) -> pd.Series:
        """Calculate market impact"""
        # Market impact = order_size / liquidity
        market_impact = order_size / (liquidity + 1e-8)
        
        return market_impact
    
    def generate_signals(self, price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate two-sided quoting signals"""
        # Calculate volatility
        volatility = self.calculate_volatility(price_data)
        
        # Calculate optimal spread
        optimal_spread = self.calculate_optimal_spread(volatility, self.inventory)
        
        # Calculate bid and ask prices
        bid_price, ask_price = self.calculate_bid_ask_prices(price_data, optimal_spread)
        
        # Simulate bid and ask volumes
        bid_volume = pd.Series(np.random.uniform(100, 1000, len(price_data)), index=price_data.index)
        ask_volume = pd.Series(np.random.uniform(100, 1000, len(price_data)), index=price_data.index)
        
        # Calculate quote imbalance
        quote_imbalance = self.calculate_quote_imbalance(bid_volume, ask_volume)
        
        # Calculate inventory risk
        inventory_risk = self.calculate_inventory_risk(self.inventory, volatility)
        
        # Calculate costs
        costs = pd.Series(0.001, index=price_data.index)  # $0.001 per trade
        
        # Calculate profit margin
        profit_margin = self.calculate_profit_margin(optimal_spread, costs)
        
        # Calculate quote quality
        quote_quality = self.calculate_quote_quality(optimal_spread, volatility)
        
        # Calculate market impact
        order_size = 100
        liquidity = bid_volume + ask_volume
        market_impact = self.calculate_market_impact(order_size, liquidity)
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['price'] = price_data
        signals['volatility'] = volatility
        signals['optimal_spread'] = optimal_spread
        signals['bid_price'] = bid_price
        signals['ask_price'] = ask_price
        signals['bid_volume'] = bid_volume
        signals['ask_volume'] = ask_volume
        signals['quote_imbalance'] = quote_imbalance
        signals['inventory_risk'] = inventory_risk
        signals['profit_margin'] = profit_margin
        signals['quote_quality'] = quote_quality
        signals['market_impact'] = market_impact
        
        # Entry signals (always quoting both sides)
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
        self.bid_quotes[symbol] = bid_price
        self.ask_quotes[symbol] = ask_price
        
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
        
        # Two-sided quoting specific metrics
        quoting_trades = returns[returns['position'] != 0]
        if len(quoting_trades) > 0:
            avg_bid_ask_spread = quoting_trades['optimal_spread'].mean()
            avg_quote_imbalance = quoting_trades['quote_imbalance'].mean()
            avg_inventory_risk = quoting_trades['inventory_risk'].mean()
            avg_profit_margin = quoting_trades['profit_margin'].mean()
        else:
            avg_bid_ask_spread = 0
            avg_quote_imbalance = 0
            avg_inventory_risk = 0
            avg_profit_margin = 0
        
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
            'avg_bid_ask_spread': avg_bid_ask_spread,
            'avg_quote_imbalance': avg_quote_imbalance,
            'avg_inventory_risk': avg_inventory_risk,
            'avg_profit_margin': avg_profit_margin
        }



def test_two_sided_quoting_strategy():
    """Test the two-sided quoting strategy"""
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
    strategy = TwoSidedQuotingStrategy(
        spread_multiplier=2.0,
        inventory_limit=1000,
        volatility_window=252,
        max_position_size=0.2
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, 'TWO_SIDED_QUOTING_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'TWO_SIDED_QUOTING_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_two_sided_quoting_strategy()
