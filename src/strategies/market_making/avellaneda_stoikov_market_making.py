# Strategy implementation

The Avellaneda-Stoikov model optimizes market making by balancing:
Inventory Risk: Holding inventory exposes to price risk
Spread Capture: Wider spreads increase profit per trade
Market Impact: Large orders move prices against you

Optimal Bid Price: b(t) = S(t) - δ/2 - γσ²(T-t)Q(t)
Optimal Ask Price: a(t) = S(t) + δ/2 + γσ²(T-t)Q(t)

Where:
S(t) is the mid-price
δ is the spread parameter
γ is the risk aversion parameter
σ² is the volatility
Q(t) is the current inventory
T-t is the time remaining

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
class MarketMakingMetrics:
    """Market making performance metrics"""
    total_pnl: float
    spread_capture: float
    inventory_risk: float
    market_impact: float
    fill_rate: float
    adverse_selection: float

class AvellanedaStoikovMarketMaking:
    """
    Advanced Avellaneda-Stoikov Market Making Strategy
    
    Features:
Dynamic spread adjustment
Inventory management
Risk control
Market impact modeling
Performance attribution
    """
    
    def __init__(self, risk_aversion: float = 0.1,
                 spread_parameter: float = 0.5,
                 volatility_window: int = 20,
                 max_inventory: float = 1000,
                 min_spread: float = 0.01,
                 max_spread: float = 0.1,
                 rebalance_frequency: int = 1):
        self.risk_aversion = risk_aversion
        self.spread_parameter = spread_parameter
        self.volatility_window = volatility_window
        self.max_inventory = max_inventory
        self.min_spread = min_spread
        self.max_spread = max_spread
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("AvellanedaStoikovMarketMaking")
        
        # Strategy state
        self.inventory = 0
        self.cash = 0
        self.positions = {}
        self.trades = []
        self.quotes = {}
        self.metrics = {}
    
    def calculate_volatility(self, prices: pd.Series) -> float:
        """Calculate rolling volatility"""
        returns = prices.pct_change().dropna()
        volatility = returns.rolling(window=self.volatility_window).std().iloc[-1]
        return volatility if not pd.isna(volatility) else 0.02
    
    def calculate_optimal_spread(self, mid_price: float, volatility: float, 
                               time_remaining: float, inventory: float) -> Tuple[float, float]:
        """Calculate optimal bid and ask prices using Avellaneda-Stoikov model"""
        # Calculate spread component
        spread_component = self.spread_parameter  volatility  np.sqrt(time_remaining)
        
        # Calculate inventory component
        inventory_component = self.risk_aversion  volatility2  time_remaining * inventory
        
        # Calculate optimal bid and ask prices
        optimal_bid = mid_price - spread_component/2 - inventory_component
        optimal_ask = mid_price + spread_component/2 + inventory_component
        
        # Apply spread limits
        spread = optimal_ask - optimal_bid
        if spread < self.min_spread:
            spread = self.min_spread
        elif spread > self.max_spread:
            spread = self.max_spread
        
        # Recalculate prices with limited spread
        optimal_bid = mid_price - spread/2 - inventory_component
        optimal_ask = mid_price + spread/2 + inventory_component
        
        return optimal_bid, optimal_ask
    
    def calculate_market_impact(self, order_size: float, volatility: float) -> float:
        """Calculate expected market impact"""
        # Simple market impact model
        impact = volatility  np.sqrt(order_size)  0.1
        return impact
    
    def simulate_order_execution(self, bid_price: float, ask_price: float, 
                               mid_price: float, volatility: float) -> Dict[str, float]:
        """Simulate order execution with market impact"""
        # Simulate bid execution
        bid_execution_prob = 0.3  # 30% chance of bid execution
        bid_executed = np.random.random() < bid_execution_prob
        
        # Simulate ask execution
        ask_execution_prob = 0.3  # 30% chance of ask execution
        ask_executed = np.random.random() < ask_execution_prob
        
        # Calculate execution prices with market impact
        bid_execution_price = bid_price
        ask_execution_price = ask_price
        
        if bid_executed:
            # Market impact on bid execution
            impact = self.calculate_market_impact(1, volatility)
            bid_execution_price = mid_price - impact
        
        if ask_executed:
            # Market impact on ask execution
            impact = self.calculate_market_impact(1, volatility)
            ask_execution_price = mid_price + impact
        
        return {
            'bid_executed': bid_executed,
            'ask_executed': ask_executed,
            'bid_execution_price': bid_execution_price,
            'ask_execution_price': ask_execution_price
        }
    
    def generate_signals(self, prices: pd.Series, symbol: str) -> pd.DataFrame:
        """Generate market making signals"""
        # Calculate volatility
        volatility = self.calculate_volatility(prices)
        
        # Generate signals
        signals = pd.DataFrame(index=prices.index)
        signals['price'] = prices
        signals['volatility'] = volatility
        signals['inventory'] = 0
        signals['cash'] = 0
        signals['bid_price'] = 0.0
        signals['ask_price'] = 0.0
        signals['spread'] = 0.0
        signals['pnl'] = 0.0
        
        # Initialize state
        self.inventory = 0
        self.cash = 0
        
        for i in range(len(signals)):
            current_price = prices.iloc[i]
            current_volatility = volatility.iloc[i] if not pd.isna(volatility.iloc[i]) else 0.02
            
            # Calculate time remaining (simplified)
            time_remaining = 1.0  # 1 day remaining
            
            # Calculate optimal spread
            optimal_bid, optimal_ask = self.calculate_optimal_spread(
                current_price, current_volatility, time_remaining, self.inventory
            )
            
            # Simulate order execution
            execution = self.simulate_order_execution(
                optimal_bid, optimal_ask, current_price, current_volatility
            )
            
            # Update inventory and cash based on executions
            if execution['bid_executed']:
                self.inventory += 1
                self.cash -= execution['bid_execution_price']
            
            if execution['ask_executed']:
                self.inventory -= 1
                self.cash += execution['ask_execution_price']
            
            # Calculate PnL
            current_pnl = self.cash + self.inventory * current_price
            
            # Update signals
            signals.iloc[i, signals.columns.get_loc('inventory')] = self.inventory
            signals.iloc[i, signals.columns.get_loc('cash')] = self.cash
            signals.iloc[i, signals.columns.get_loc('bid_price')] = optimal_bid
            signals.iloc[i, signals.columns.get_loc('ask_price')] = optimal_ask
            signals.iloc[i, signals.columns.get_loc('spread')] = optimal_ask - optimal_bid
            signals.iloc[i, signals.columns.get_loc('pnl')] = current_pnl
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate strategy returns
        returns['strategy_return'] = signals['pnl'].pct_change()
        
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
        
        # Market making specific metrics
        avg_spread = returns['spread'].mean()
        avg_inventory = returns['inventory'].mean()
        inventory_volatility = returns['inventory'].std()
        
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
            'avg_spread': avg_spread,
            'avg_inventory': avg_inventory,
            'inventory_volatility': inventory_volatility
        }
    
    def optimize_parameters(self, prices: pd.Series, symbol: str) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        risk_aversions = [0.05, 0.1, 0.15, 0.2]
        spread_parameters = [0.3, 0.5, 0.7, 1.0]
        volatility_windows = [10, 20, 30, 40]
        max_inventories = [500, 1000, 1500, 2000]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for risk_aversion in risk_aversions:
            for spread_param in spread_parameters:
                for vol_window in volatility_windows:
                    for max_inv in max_inventories:
                        # Update parameters
                        self.risk_aversion = risk_aversion
                        self.spread_parameter = spread_param
                        self.volatility_window = vol_window
                        self.max_inventory = max_inv
                        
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
                                    'risk_aversion': risk_aversion,
                                    'spread_parameter': spread_param,
                                    'volatility_window': vol_window,
                                    'max_inventory': max_inv,
                                    'sharpe_ratio': best_sharpe,
                                    'annual_return': metrics.get('annual_return', 0),
                                    'max_drawdown': metrics.get('max_drawdown', 0)
                                }
                        
                        except Exception as e:
                            self.logger.warning(f"Error optimizing parameters: {e}")
                            continue
        
        return best_params



def test_avellaneda_stoikov_market_making():
    """Test the Avellaneda-Stoikov market making strategy"""
    # Generate synthetic price data
    np.random.seed(42)
    n = 1000
    
    # Generate price series with some volatility
    returns = np.random.normal(0, 0.02, n)
    prices = 100 * np.cumprod(1 + returns)
    
    # Convert to pandas Series
    price_series = pd.Series(prices, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = AvellanedaStoikovMarketMaking(
        risk_aversion=0.1,
        spread_parameter=0.5,
        volatility_window=20,
        max_inventory=1000,
        min_spread=0.01,
        max_spread=0.1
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
    test_avellaneda_stoikov_market_making()
