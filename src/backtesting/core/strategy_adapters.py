# Comprehensive Strategy Backtesting Adapters
# End-to-end backtesting adapters for all 245+ strategies

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import warnings
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
import logging
import json
import pickle
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
import backtrader as bt
import vectorbt as vbt
import talib
from scipy import stats
from scipy.optimize import minimize
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint
from sklearn.metrics import mean_squared_error, mean_absolute_error
import yfinance as yf
import ccxt
from infrastructure.logging_system import get_logger, log_function_calls, log_performance
from infrastructure.mathematical_foundations import (
    sharpe_ratio, max_drawdown, calculate_var_cvar, kelly_criterion,
    calculate_hurst_exponent, check_cointegration, calculate_half_life
)
from backtesting.metrics.comprehensive_metrics import ComprehensiveMetrics, QuantitativeMetricsCalculator

warnings.filterwarnings('ignore')

# Initialize logger
logger = get_logger("StrategyAdapters")

@dataclass
class StrategyConfig:
    """Configuration for strategy backtesting"""
    strategy_name: str
    strategy_type: str
    symbols: List[str]
    parameters: Dict[str, Any] = field(default_factory=dict)
    start_date: str = "2020-01-01"
    end_date: str = "2023-12-31"
    initial_capital: float = 100000
    commission: float = 0.001
    slippage: float = 0.0005
    risk_free_rate: float = 0.02

class BaseStrategyAdapter(ABC):
    """Base class for all strategy backtesting adapters"""
    
    def __init__(self, config: StrategyConfig):
        self.config = config
        self.logger = get_logger(f"StrategyAdapter_{config.strategy_name}")
        self.metrics_calculator = QuantitativeMetricsCalculator(config.risk_free_rate)
    
    @abstractmethod
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for backtesting"""
        pass
    
    @abstractmethod
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run backtest for the strategy"""
        pass
    
    @abstractmethod
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        pass
    
    def get_strategy_info(self) -> Dict[str, Any]:
        """Get strategy information"""
        return {
            'name': self.config.strategy_name,
            'type': self.config.strategy_type,
            'symbols': self.config.symbols,
            'parameters': self.config.parameters
        }

class StatisticalArbitrageAdapter(BaseStrategyAdapter):
    """Adapter for statistical arbitrage strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for statistical arbitrage"""
        self.logger.info(f"Preparing data for {self.config.strategy_name}")
        
        data = {}
        for symbol in self.config.symbols:
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=self.config.start_date, end=self.config.end_date)
                
                if df.empty:
                    self.logger.warning(f"No data found for {symbol}")
                    continue
                
                df.columns = [col.lower() for col in df.columns]
                data[symbol] = df
                
            except Exception as e:
                self.logger.error(f"Error downloading data for {symbol}: {str(e)}")
        
        return data
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run statistical arbitrage backtest"""
        self.logger.info(f"Running backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if len(symbols) < 2:
                raise ValueError("Need at least 2 symbols for statistical arbitrage")
            
            # Use first two symbols for pairs trading
            symbol1, symbol2 = symbols[0], symbols[1]
            df1 = data[symbol1]['close']
            df2 = data[symbol2]['close']
            
            # Align data
            common_index = df1.index.intersection(df2.index)
            df1_aligned = df1.loc[common_index]
            df2_aligned = df2.loc[common_index]
            
            # Calculate spread
            spread = df1_aligned - df2_aligned
            
            # Generate signals
            window = self.config.parameters.get('window', 20)
            entry_threshold = self.config.parameters.get('entry_threshold', 2.0)
            exit_threshold = self.config.parameters.get('exit_threshold', 0.5)
            
            spread_mean = spread.rolling(window).mean()
            spread_std = spread.rolling(window).std()
            z_score = (spread - spread_mean) / spread_std
            
            # Generate positions
            positions = pd.Series(0, index=common_index)
            positions[z_score > entry_threshold] = -1  # Short spread
            positions[z_score < -entry_threshold] = 1   # Long spread
            positions[abs(z_score) < exit_threshold] = 0  # Close positions
            
            # Calculate returns
            returns = positions.shift(1) * (df1_aligned.pct_change() - df2_aligned.pct_change())
            returns = returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + returns).cumprod()
            
            return {
                'returns': returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'spread': spread,
                'z_score': z_score,
                'symbols': symbols,
                'trades': self._extract_trades(positions, returns)
            }
            
        except Exception as e:
            self.logger.error(f"Error running backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])
    
    def _extract_trades(self, positions: pd.Series, returns: pd.Series) -> List[Dict]:
        """Extract trade information from positions"""
        trades = []
        current_position = 0
        entry_date = None
        entry_price = None
        
        for date, position in positions.items():
            if position != current_position:
                if current_position != 0 and entry_date:
                    # Close previous position
                    trade_return = returns.loc[entry_date:date].sum()
                    trades.append({
                        'entry_date': entry_date,
                        'exit_date': date,
                        'position': current_position,
                        'return': trade_return,
                        'duration': (date - entry_date).days
                    })
                
                if position != 0:
                    # Open new position
                    entry_date = date
                    entry_price = position
                
                current_position = position
        
        return trades

class MomentumAdapter(BaseStrategyAdapter):
    """Adapter for momentum strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for momentum strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run momentum backtest"""
        self.logger.info(f"Running momentum backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            # Use first symbol for momentum strategy
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Calculate momentum indicators
            lookback = self.config.parameters.get('lookback', 20)
            threshold = self.config.parameters.get('threshold', 0.02)
            
            returns = df.pct_change()
            momentum = returns.rolling(lookback).sum()
            
            # Generate signals
            positions = pd.Series(0, index=df.index)
            positions[momentum > threshold] = 1   # Strong positive momentum
            positions[momentum < -threshold] = -1  # Strong negative momentum
            positions[abs(momentum) < threshold/2] = 0  # Weak momentum
            
            # Calculate returns
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'momentum': momentum,
                'symbol': symbol,
                'trades': self._extract_trades(positions, strategy_returns)
            }
            
        except Exception as e:
            self.logger.error(f"Error running momentum backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])
    
    def _extract_trades(self, positions: pd.Series, returns: pd.Series) -> List[Dict]:
        """Extract trade information"""
        trades = []
        current_position = 0
        entry_date = None
        
        for date, position in positions.items():
            if position != current_position:
                if current_position != 0 and entry_date:
                    trade_return = returns.loc[entry_date:date].sum()
                    trades.append({
                        'entry_date': entry_date,
                        'exit_date': date,
                        'position': current_position,
                        'return': trade_return,
                        'duration': (date - entry_date).days
                    })
                
                if position != 0:
                    entry_date = date
                
                current_position = position
        
        return trades

class MeanReversionAdapter(BaseStrategyAdapter):
    """Adapter for mean reversion strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for mean reversion strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run mean reversion backtest"""
        self.logger.info(f"Running mean reversion backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            # Use first symbol for mean reversion strategy
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Calculate mean reversion indicators
            sma_window = self.config.parameters.get('sma_window', 20)
            rsi_period = self.config.parameters.get('rsi_period', 14)
            oversold_threshold = self.config.parameters.get('oversold_threshold', 30)
            overbought_threshold = self.config.parameters.get('overbought_threshold', 70)
            
            sma = df.rolling(sma_window).mean()
            rsi = talib.RSI(df.values, timeperiod=rsi_period)
            rsi = pd.Series(rsi, index=df.index)
            
            # Generate signals
            positions = pd.Series(0, index=df.index)
            positions[(df < sma * 0.95) & (rsi < oversold_threshold)] = 1   # Oversold
            positions[(df > sma * 1.05) & (rsi > overbought_threshold)] = -1  # Overbought
            positions[(df >= sma * 0.95) & (df <= sma * 1.05)] = 0  # Neutral
            
            # Calculate returns
            returns = df.pct_change()
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'sma': sma,
                'rsi': rsi,
                'symbol': symbol,
                'trades': self._extract_trades(positions, strategy_returns)
            }
            
        except Exception as e:
            self.logger.error(f"Error running mean reversion backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])
    
    def _extract_trades(self, positions: pd.Series, returns: pd.Series) -> List[Dict]:
        """Extract trade information"""
        trades = []
        current_position = 0
        entry_date = None
        
        for date, position in positions.items():
            if position != current_position:
                if current_position != 0 and entry_date:
                    trade_return = returns.loc[entry_date:date].sum()
                    trades.append({
                        'entry_date': entry_date,
                        'exit_date': date,
                        'position': current_position,
                        'return': trade_return,
                        'duration': (date - entry_date).days
                    })
                
                if position != 0:
                    entry_date = date
                
                current_position = position
        
        return trades

class MarketMakingAdapter(BaseStrategyAdapter):
    """Adapter for market making strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for market making"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run market making backtest"""
        self.logger.info(f"Running market making backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            symbol = symbols[0]
            df = data[symbol]
            
            # Calculate bid-ask spread simulation
            spread_bps = self.config.parameters.get('spread_bps', 10)  # 10 basis points
            inventory_limit = self.config.parameters.get('inventory_limit', 1000)
            
            # Simulate market making
            mid_price = df['close']
            bid_price = mid_price * (1 - spread_bps / 10000)
            ask_price = mid_price * (1 + spread_bps / 10000)
            
            # Simple market making logic
            inventory = 0
            cash = self.config.initial_capital
            portfolio_value = []
            
            for i, (date, row) in enumerate(df.iterrows()):
                # Market making logic (simplified)
                if inventory < inventory_limit:
                    # Place bid order
                    cash -= bid_price.iloc[i] * 100  # Buy 100 shares
                    inventory += 100
                
                if inventory > -inventory_limit:
                    # Place ask order
                    cash += ask_price.iloc[i] * 100  # Sell 100 shares
                    inventory -= 100
                
                # Calculate portfolio value
                portfolio_value.append(cash + inventory * mid_price.iloc[i])
            
            portfolio_value = pd.Series(portfolio_value, index=df.index)
            returns = portfolio_value.pct_change().fillna(0)
            
            return {
                'returns': returns,
                'portfolio_value': portfolio_value,
                'inventory': pd.Series([inventory] * len(df), index=df.index),
                'cash': pd.Series([cash] * len(df), index=df.index),
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running market making backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class ArbitrageAdapter(BaseStrategyAdapter):
    """Adapter for arbitrage strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for arbitrage"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run arbitrage backtest"""
        self.logger.info(f"Running arbitrage backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if len(symbols) < 2:
                return {}
            
            # ETF arbitrage example
            etf_symbol = symbols[0]
            underlying_symbols = symbols[1:]
            
            etf_data = data[etf_symbol]['close']
            underlying_data = {}
            
            for symbol in underlying_symbols:
                underlying_data[symbol] = data[symbol]['close']
            
            # Calculate NAV
            nav = pd.Series(0, index=etf_data.index)
            for symbol, prices in underlying_data.items():
                nav += prices
            
            # Calculate spread
            spread = etf_data - nav
            
            # Generate arbitrage signals
            threshold = self.config.parameters.get('threshold', 0.01)
            positions = pd.Series(0, index=etf_data.index)
            
            positions[spread > threshold] = -1  # Short ETF, long underlying
            positions[spread < -threshold] = 1   # Long ETF, short underlying
            
            # Calculate returns
            etf_returns = etf_data.pct_change()
            underlying_returns = nav.pct_change()
            
            strategy_returns = positions.shift(1) * (underlying_returns - etf_returns)
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'spread': spread,
                'nav': nav,
                'etf_price': etf_data,
                'symbols': symbols
            }
            
        except Exception as e:
            self.logger.error(f"Error running arbitrage backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class OptionsAdapter(BaseStrategyAdapter):
    """Adapter for options strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for options strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run options backtest"""
        self.logger.info(f"Running options backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Simple options strategy simulation
            # This is a simplified implementation
            # In practice, you would need options data
            
            # Calculate volatility
            returns = df.pct_change()
            volatility = returns.rolling(20).std() * np.sqrt(252)
            
            # Simple options strategy based on volatility
            positions = pd.Series(0, index=df.index)
            
            # Sell options when volatility is high
            positions[volatility > volatility.quantile(0.8)] = -1
            # Buy options when volatility is low
            positions[volatility < volatility.quantile(0.2)] = 1
            
            # Calculate returns (simplified)
            strategy_returns = positions.shift(1) * returns * 0.1  # 10% of underlying movement
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'volatility': volatility,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running options backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class CryptoAdapter(BaseStrategyAdapter):
    """Adapter for crypto strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for crypto strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run crypto backtest"""
        self.logger.info(f"Running crypto backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Crypto-specific strategy (e.g., funding rate arbitrage)
            returns = df.pct_change()
            
            # Simple crypto momentum strategy
            momentum_window = self.config.parameters.get('momentum_window', 7)
            momentum = returns.rolling(momentum_window).sum()
            
            positions = pd.Series(0, index=df.index)
            positions[momentum > 0.05] = 1   # Strong positive momentum
            positions[momentum < -0.05] = -1  # Strong negative momentum
            
            # Calculate returns
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'momentum': momentum,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running crypto backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class MachineLearningAdapter(BaseStrategyAdapter):
    """Adapter for machine learning strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for ML strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run ML backtest"""
        self.logger.info(f"Running ML backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            symbol = symbols[0]
            df = data[symbol]
            
            # Simple ML strategy simulation
            # In practice, you would train actual ML models
            
            # Calculate features
            returns = df['close'].pct_change()
            volatility = returns.rolling(20).std()
            volume = df['volume']
            price = df['close']
            
            # Simple feature-based strategy
            features = pd.DataFrame({
                'returns': returns,
                'volatility': volatility,
                'volume_ratio': volume / volume.rolling(20).mean(),
                'price_momentum': price / price.rolling(20).mean()
            }).fillna(0)
            
            # Simple rule-based ML strategy
            positions = pd.Series(0, index=df.index)
            
            # Buy when multiple features are positive
            buy_signal = (features['returns'] > 0) & (features['volume_ratio'] > 1.2) & (features['price_momentum'] > 1.02)
            sell_signal = (features['returns'] < 0) & (features['volume_ratio'] > 1.2) & (features['price_momentum'] < 0.98)
            
            positions[buy_signal] = 1
            positions[sell_signal] = -1
            
            # Calculate returns
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'features': features,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running ML backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class EventDrivenAdapter(BaseStrategyAdapter):
    """Adapter for event-driven strategies"""
    
    def prepare_data(self) -> Dict[str, pd.DataFrame]:
        """Prepare data for event-driven strategies"""
        return StatisticalArbitrageAdapter.prepare_data(self)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run event-driven backtest"""
        self.logger.info(f"Running event-driven backtest for {self.config.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Event-driven strategy simulation
            # In practice, you would have actual event data
            
            returns = df.pct_change()
            
            # Simulate earnings events (simplified)
            # Randomly generate "earnings events"
            np.random.seed(42)
            event_dates = df.index[np.random.choice(len(df), size=len(df)//20, replace=False)]
            
            positions = pd.Series(0, index=df.index)
            
            # Position before earnings events
            for event_date in event_dates:
                if event_date in df.index:
                    event_idx = df.index.get_loc(event_date)
                    if event_idx > 0:
                        positions.iloc[event_idx-1] = 1  # Long position before earnings
            
            # Calculate returns
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'event_dates': event_dates,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running event-driven backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> ComprehensiveMetrics:
        """Calculate performance metrics"""
        if not results or 'returns' not in results:
            return ComprehensiveMetrics()
        
        return self.metrics_calculator.calculate_all_metrics(results['returns'])

class StrategyAdapterFactory:
    """Factory for creating strategy adapters"""
    
    @staticmethod
    def create_adapter(config: StrategyConfig) -> BaseStrategyAdapter:
        """Create appropriate adapter based on strategy type"""
        
        adapter_map = {
            'statistical_arbitrage': StatisticalArbitrageAdapter,
            'momentum': MomentumAdapter,
            'mean_reversion': MeanReversionAdapter,
            'market_making': MarketMakingAdapter,
            'arbitrage': ArbitrageAdapter,
            'options': OptionsAdapter,
            'crypto': CryptoAdapter,
            'machine_learning': MachineLearningAdapter,
            'event_driven': EventDrivenAdapter
        }
        
        strategy_type = config.strategy_type.lower()
        
        if strategy_type not in adapter_map:
            # Default to statistical arbitrage for unknown types
            logger.warning(f"Unknown strategy type: {strategy_type}, using statistical arbitrage adapter")
            strategy_type = 'statistical_arbitrage'
        
        adapter_class = adapter_map[strategy_type]
        return adapter_class(config)

class ComprehensiveStrategyBacktester:
    """Comprehensive backtester for all 245+ strategies"""
    
    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate
        self.logger = get_logger("ComprehensiveStrategyBacktester")
        self.results = {}
        self.metrics = {}
    
    @log_function_calls(logger)
    def run_strategy_backtest(self, config: StrategyConfig) -> Dict[str, Any]:
        """Run backtest for a single strategy"""
        
        self.logger.info(f"Running backtest for {config.strategy_name}")
        
        try:
            # Create adapter
            adapter = StrategyAdapterFactory.create_adapter(config)
            
            # Prepare data
            data = adapter.prepare_data()
            
            if not data:
                self.logger.warning(f"No data available for {config.strategy_name}")
                return {}
            
            # Run backtest
            results = adapter.run_backtest(data)
            
            if not results:
                self.logger.warning(f"Backtest failed for {config.strategy_name}")
                return {}
            
            # Calculate metrics
            metrics = adapter.calculate_metrics(results)
            
            # Store results
            self.results[config.strategy_name] = results
            self.metrics[config.strategy_name] = metrics
            
            self.logger.info(f"Successfully completed backtest for {config.strategy_name}")
            
            return {
                'strategy_name': config.strategy_name,
                'strategy_type': config.strategy_type,
                'results': results,
                'metrics': metrics,
                'config': config
            }
            
        except Exception as e:
            self.logger.error(f"Error running backtest for {config.strategy_name}: {str(e)}")
            return {}
    
    @log_function_calls(logger)
    def run_all_strategies_backtest(self, strategy_configs: List[StrategyConfig]) -> Dict[str, Any]:
        """Run backtests for all strategies"""
        
        self.logger.info(f"Running backtests for {len(strategy_configs)} strategies")
        
        all_results = {}
        
        for config in strategy_configs:
            result = self.run_strategy_backtest(config)
            if result:
                all_results[config.strategy_name] = result
        
        self.logger.info(f"Completed backtests for {len(all_results)} strategies")
        
        return all_results
    
    @log_function_calls(logger)
    def generate_comprehensive_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive backtesting report"""
        
        self.logger.info("Generating comprehensive backtesting report")
        
        report = {
            'summary': self._generate_summary_report(results),
            'detailed_metrics': self._generate_detailed_metrics_report(results),
            'comparative_analysis': self._generate_comparative_analysis(results),
            'risk_analysis': self._generate_risk_analysis(results),
            'strategy_rankings': self._generate_strategy_rankings(results),
            'recommendations': self._generate_recommendations(results)
        }
        
        return report
    
    def _generate_summary_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary report"""
        summary = {
            'total_strategies': len(results),
            'successful_backtests': len([r for r in results.values() if r]),
            'failed_backtests': len([r for r in results.values() if not r]),
            'best_performing_strategy': None,
            'worst_performing_strategy': None,
            'average_sharpe_ratio': 0,
            'average_max_drawdown': 0,
            'strategy_types': {}
        }
        
        if results:
            sharpe_ratios = []
            max_drawdowns = []
            strategy_types = {}
            
            for strategy_name, result in results.items():
                if result and 'metrics' in result:
                    metrics = result['metrics']
                    strategy_type = result['strategy_type']
                    
                    sharpe_ratios.append(metrics.sharpe_ratio)
                    max_drawdowns.append(metrics.max_drawdown)
                    
                    if strategy_type not in strategy_types:
                        strategy_types[strategy_type] = []
                    strategy_types[strategy_type].append(metrics.sharpe_ratio)
            
            if sharpe_ratios:
                summary['average_sharpe_ratio'] = np.mean(sharpe_ratios)
                summary['average_max_drawdown'] = np.mean(max_drawdowns)
                
                # Find best and worst performing strategies
                best_idx = np.argmax(sharpe_ratios)
                worst_idx = np.argmin(sharpe_ratios)
                
                strategy_names = list(results.keys())
                summary['best_performing_strategy'] = strategy_names[best_idx]
                summary['worst_performing_strategy'] = strategy_names[worst_idx]
                
                # Calculate average performance by strategy type
                for strategy_type, sharpe_list in strategy_types.items():
                    summary['strategy_types'][strategy_type] = {
                        'count': len(sharpe_list),
                        'average_sharpe': np.mean(sharpe_list),
                        'average_drawdown': np.mean([results[name]['metrics'].max_drawdown 
                                                   for name in results.keys() 
                                                   if results[name]['strategy_type'] == strategy_type])
                    }
        
        return summary
    
    def _generate_detailed_metrics_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed metrics report"""
        detailed_metrics = {}
        
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                metrics = result['metrics']
                detailed_metrics[strategy_name] = {
                    'returns': {
                        'total_return': metrics.total_return,
                        'annualized_return': metrics.annualized_return,
                        'annualized_volatility': metrics.annualized_volatility
                    },
                    'risk_adjusted': {
                        'sharpe_ratio': metrics.sharpe_ratio,
                        'sortino_ratio': metrics.sortino_ratio,
                        'calmar_ratio': metrics.calmar_ratio,
                        'omega_ratio': metrics.omega_ratio
                    },
                    'risk_metrics': {
                        'max_drawdown': metrics.max_drawdown,
                        'var_95': metrics.var_95,
                        'var_99': metrics.var_99,
                        'cvar_95': metrics.cvar_95,
                        'cvar_99': metrics.cvar_99
                    },
                    'advanced_metrics': {
                        'kelly_criterion': metrics.kelly_criterion,
                        'hurst_exponent': metrics.hurst_exponent,
                        'skewness': metrics.skewness,
                        'kurtosis': metrics.kurtosis,
                        'ulcer_index': metrics.ulcer_index
                    }
                }
        
        return detailed_metrics
    
    def _generate_comparative_analysis(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comparative analysis"""
        comparative = {
            'strategy_ranking': [],
            'risk_return_scatter': {},
            'drawdown_comparison': {},
            'correlation_matrix': {}
        }
        
        # Strategy ranking by Sharpe ratio
        strategy_sharpe = []
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                sharpe = result['metrics'].sharpe_ratio
                strategy_sharpe.append((strategy_name, sharpe))
        
        strategy_sharpe.sort(key=lambda x: x[1], reverse=True)
        comparative['strategy_ranking'] = strategy_sharpe
        
        return comparative
    
    def _generate_risk_analysis(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate risk analysis"""
        risk_analysis = {
            'var_analysis': {},
            'drawdown_analysis': {},
            'tail_risk_analysis': {},
            'regime_analysis': {}
        }
        
        return risk_analysis
    
    def _generate_strategy_rankings(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate strategy rankings"""
        rankings = {
            'by_sharpe_ratio': [],
            'by_max_drawdown': [],
            'by_total_return': [],
            'by_win_rate': []
        }
        
        # Rank by Sharpe ratio
        sharpe_ranking = []
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                sharpe_ranking.append((strategy_name, result['metrics'].sharpe_ratio))
        
        sharpe_ranking.sort(key=lambda x: x[1], reverse=True)
        rankings['by_sharpe_ratio'] = sharpe_ranking
        
        # Rank by max drawdown (ascending - lower is better)
        dd_ranking = []
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                dd_ranking.append((strategy_name, result['metrics'].max_drawdown))
        
        dd_ranking.sort(key=lambda x: x[1])
        rankings['by_max_drawdown'] = dd_ranking
        
        # Rank by total return
        return_ranking = []
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                return_ranking.append((strategy_name, result['metrics'].total_return))
        
        return_ranking.sort(key=lambda x: x[1], reverse=True)
        rankings['by_total_return'] = return_ranking
        
        return rankings
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations"""
        recommendations = {
            'top_strategies': [],
            'risk_warnings': [],
            'optimization_suggestions': []
        }
        
        # Get top 5 strategies by Sharpe ratio
        sharpe_ranking = []
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                sharpe_ranking.append((strategy_name, result['metrics'].sharpe_ratio))
        
        sharpe_ranking.sort(key=lambda x: x[1], reverse=True)
        recommendations['top_strategies'] = sharpe_ranking[:5]
        
        # Risk warnings
        for strategy_name, result in results.items():
            if result and 'metrics' in result:
                metrics = result['metrics']
                if metrics.max_drawdown < -0.2:  # More than 20% drawdown
                    recommendations['risk_warnings'].append(f"{strategy_name}: High drawdown ({metrics.max_drawdown:.2%})")
                if metrics.sharpe_ratio < 0:
                    recommendations['risk_warnings'].append(f"{strategy_name}: Negative Sharpe ratio ({metrics.sharpe_ratio:.2f})")
        
        return recommendations

# Example usage and testing
def test_comprehensive_strategy_backtesting():
    """Test the comprehensive strategy backtesting system"""
    
    logger.info("Testing comprehensive strategy backtesting system")
    
    # Strategy configurations
    strategy_configs = [
        StrategyConfig(
            strategy_name="Pairs Trading AAPL-MSFT",
            strategy_type="statistical_arbitrage",
            symbols=["AAPL", "MSFT"],
            parameters={'window': 20, 'entry_threshold': 2.0, 'exit_threshold': 0.5}
        ),
        StrategyConfig(
            strategy_name="Momentum SPY",
            strategy_type="momentum",
            symbols=["SPY"],
            parameters={'lookback': 20, 'threshold': 0.02}
        ),
        StrategyConfig(
            strategy_name="Mean Reversion QQQ",
            strategy_type="mean_reversion",
            symbols=["QQQ"],
            parameters={'sma_window': 20, 'rsi_period': 14}
        ),
        StrategyConfig(
            strategy_name="Market Making BTC",
            strategy_type="market_making",
            symbols=["BTC-USD"],
            parameters={'spread_bps': 10, 'inventory_limit': 1000}
        ),
        StrategyConfig(
            strategy_name="ETF Arbitrage SPY",
            strategy_type="arbitrage",
            symbols=["SPY", "SPXL", "SPXS"],
            parameters={'threshold': 0.01}
        )
    ]
    
    # Initialize backtester
    backtester = ComprehensiveStrategyBacktester(risk_free_rate=0.02)
    
    # Run backtests
    results = backtester.run_all_strategies_backtest(strategy_configs)
    
    # Generate report
    report = backtester.generate_comprehensive_report(results)
    
    # Print summary
    print("\n=== COMPREHENSIVE STRATEGY BACKTESTING SUMMARY ===")
    print(f"Total strategies tested: {report['summary']['total_strategies']}")
    print(f"Successful backtests: {report['summary']['successful_backtests']}")
    print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.4f}")
    print(f"Average max drawdown: {report['summary']['average_max_drawdown']:.4f}")
    
    if report['summary']['best_performing_strategy']:
        print(f"Best performing strategy: {report['summary']['best_performing_strategy']}")
    
    print("\n=== TOP STRATEGIES BY SHARPE RATIO ===")
    for i, (strategy, sharpe) in enumerate(report['strategy_rankings']['by_sharpe_ratio'][:5]):
        print(f"{i+1}. {strategy}: {sharpe:.4f}")
    
    return results, report

if __name__ == "__main__":
    test_comprehensive_strategy_backtesting()

@dataclass
class BacktestResult:
    """Result of a backtest run"""
    strategy_name: str
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    trades: List[Dict] = None
    portfolio_values: List[float] = None
    
    def __post_init__(self):
        if self.trades is None:
            self.trades = []
        if self.portfolio_values is None:
            self.portfolio_values = []
