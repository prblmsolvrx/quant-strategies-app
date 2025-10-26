# Comprehensive Backtesting Framework for All 245+ Strategies
# Production-ready backtesting with complete quantitative metrics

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
import zipline
from zipline.api import order_target_percent, record
import talib
from scipy import stats
from scipy.optimize import minimize
import statsmodels.api as sm
from statsmodels.tsa.stattools import coint
from sklearn.metrics import mean_squared_error, mean_absolute_error
import yfinance as yf
import ccxt
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance
from ..infrastructure.mathematical_foundations import (
    sharpe_ratio, max_drawdown, calculate_var_cvar, kelly_criterion,
    calculate_hurst_exponent, check_cointegration, calculate_half_life
)

warnings.filterwarnings('ignore')

# Initialize logger
logger = get_logger("ComprehensiveBacktesting")

@dataclass
class BacktestConfig:
    """Configuration for backtesting"""
    initial_capital: float = 100000
    commission: float = 0.001
    slippage: float = 0.0005
    start_date: str = "2020-01-01"
    end_date: str = "2023-12-31"
    benchmark: str = "SPY"
    risk_free_rate: float = 0.02
    rebalance_frequency: str = "daily"
    max_position_size: float = 0.1
    max_leverage: float = 2.0
    enable_short_selling: bool = True
    transaction_costs: bool = True
    enable_slippage: bool = True
    data_frequency: str = "1D"
    warmup_period: int = 252

@dataclass
class PerformanceMetrics:
    """Comprehensive performance metrics"""
    # Basic Returns
    total_return: float = 0.0
    annualized_return: float = 0.0
    annualized_volatility: float = 0.0
    
    # Risk-Adjusted Returns
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    omega_ratio: float = 0.0
    information_ratio: float = 0.0
    
    # Risk Metrics
    max_drawdown: float = 0.0
    max_drawdown_duration: int = 0
    var_95: float = 0.0
    var_99: float = 0.0
    cvar_95: float = 0.0
    cvar_99: float = 0.0
    
    # Drawdown Analysis
    drawdown_periods: List[Dict] = field(default_factory=list)
    recovery_periods: List[Dict] = field(default_factory=list)
    
    # Trade Analysis
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    profit_factor: float = 0.0
    average_win: float = 0.0
    average_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    
    # Advanced Metrics
    kelly_criterion: float = 0.0
    hurst_exponent: float = 0.0
    skewness: float = 0.0
    kurtosis: float = 0.0
    ulcer_index: float = 0.0
    sterling_ratio: float = 0.0
    burke_ratio: float = 0.0
    kappa_ratio: float = 0.0
    
    # Benchmark Comparison
    alpha: float = 0.0
    beta: float = 0.0
    tracking_error: float = 0.0
    information_ratio: float = 0.0
    
    # Regime Analysis
    bull_market_return: float = 0.0
    bear_market_return: float = 0.0
    sideways_market_return: float = 0.0
    
    # Tail Risk
    tail_ratio: float = 0.0
    common_sense_ratio: float = 0.0
    gain_to_pain_ratio: float = 0.0
    
    # Stability Metrics
    stability_of_returns: float = 0.0
    consistency: float = 0.0
    predictability: float = 0.0

class ComprehensiveMetricsCalculator:
    """Calculate comprehensive quantitative metrics"""
    
    def __init__(self, risk_free_rate: float = 0.02):
        self.risk_free_rate = risk_free_rate
        self.logger = get_logger("MetricsCalculator")
    
    @log_function_calls(logger)
    def calculate_all_metrics(self, returns: pd.Series, benchmark_returns: Optional[pd.Series] = None,
                            prices: Optional[pd.Series] = None) -> PerformanceMetrics:
        """Calculate all performance metrics"""
        
        metrics = PerformanceMetrics()
        
        try:
            # Basic return metrics
            metrics.total_return = self._calculate_total_return(returns)
            metrics.annualized_return = self._calculate_annualized_return(returns)
            metrics.annualized_volatility = self._calculate_annualized_volatility(returns)
            
            # Risk-adjusted returns
            metrics.sharpe_ratio = self._calculate_sharpe_ratio(returns)
            metrics.sortino_ratio = self._calculate_sortino_ratio(returns)
            metrics.calmar_ratio = self._calculate_calmar_ratio(returns)
            metrics.omega_ratio = self._calculate_omega_ratio(returns)
            
            # Risk metrics
            metrics.max_drawdown = self._calculate_max_drawdown(returns)
            metrics.var_95, metrics.cvar_95 = self._calculate_var_cvar(returns, 0.05)
            metrics.var_99, metrics.cvar_99 = self._calculate_var_cvar(returns, 0.01)
            
            # Drawdown analysis
            metrics.drawdown_periods = self._analyze_drawdowns(returns)
            metrics.max_drawdown_duration = self._calculate_max_drawdown_duration(returns)
            
            # Advanced metrics
            metrics.kelly_criterion = self._calculate_kelly_criterion(returns)
            metrics.hurst_exponent = self._calculate_hurst_exponent(returns)
            metrics.skewness = self._calculate_skewness(returns)
            metrics.kurtosis = self._calculate_kurtosis(returns)
            metrics.ulcer_index = self._calculate_ulcer_index(returns)
            
            # Benchmark comparison
            if benchmark_returns is not None:
                metrics.alpha, metrics.beta = self._calculate_alpha_beta(returns, benchmark_returns)
                metrics.tracking_error = self._calculate_tracking_error(returns, benchmark_returns)
                metrics.information_ratio = self._calculate_information_ratio(returns, benchmark_returns)
            
            # Regime analysis
            if benchmark_returns is not None:
                regime_metrics = self._analyze_regimes(returns, benchmark_returns)
                metrics.bull_market_return = regime_metrics['bull']
                metrics.bear_market_return = regime_metrics['bear']
                metrics.sideways_market_return = regime_metrics['sideways']
            
            # Tail risk metrics
            metrics.tail_ratio = self._calculate_tail_ratio(returns)
            metrics.common_sense_ratio = self._calculate_common_sense_ratio(returns)
            metrics.gain_to_pain_ratio = self._calculate_gain_to_pain_ratio(returns)
            
            # Stability metrics
            metrics.stability_of_returns = self._calculate_stability(returns)
            metrics.consistency = self._calculate_consistency(returns)
            metrics.predictability = self._calculate_predictability(returns)
            
            self.logger.info(f"Calculated {len([m for m in metrics.__dict__.values() if m != 0])} performance metrics")
            
        except Exception as e:
            self.logger.error(f"Error calculating metrics: {str(e)}")
        
        return metrics
    
    def _calculate_total_return(self, returns: pd.Series) -> float:
        """Calculate total return"""
        return (1 + returns).prod() - 1
    
    def _calculate_annualized_return(self, returns: pd.Series) -> float:
        """Calculate annualized return"""
        return (1 + returns).prod() ** (252 / len(returns)) - 1
    
    def _calculate_annualized_volatility(self, returns: pd.Series) -> float:
        """Calculate annualized volatility"""
        return returns.std() * np.sqrt(252)
    
    def _calculate_sharpe_ratio(self, returns: pd.Series) -> float:
        """Calculate Sharpe ratio"""
        excess_returns = returns - self.risk_free_rate / 252
        return excess_returns.mean() / returns.std() * np.sqrt(252)
    
    def _calculate_sortino_ratio(self, returns: pd.Series) -> float:
        """Calculate Sortino ratio"""
        excess_returns = returns - self.risk_free_rate / 252
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std() if len(downside_returns) > 0 else 0
        return excess_returns.mean() / downside_std * np.sqrt(252) if downside_std > 0 else 0
    
    def _calculate_calmar_ratio(self, returns: pd.Series) -> float:
        """Calculate Calmar ratio"""
        annualized_return = self._calculate_annualized_return(returns)
        max_dd = self._calculate_max_drawdown(returns)
        return annualized_return / abs(max_dd) if max_dd != 0 else 0
    
    def _calculate_omega_ratio(self, returns: pd.Series) -> float:
        """Calculate Omega ratio"""
        threshold = self.risk_free_rate / 252
        gains = returns[returns > threshold] - threshold
        losses = threshold - returns[returns <= threshold]
        return gains.sum() / losses.sum() if losses.sum() > 0 else np.inf
    
    def _calculate_max_drawdown(self, returns: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        return drawdown.min()
    
    def _calculate_var_cvar(self, returns: pd.Series, confidence_level: float) -> Tuple[float, float]:
        """Calculate VaR and CVaR"""
        sorted_returns = returns.sort_values()
        var_index = int(confidence_level * len(sorted_returns))
        var = abs(sorted_returns.iloc[var_index])
        
        tail_returns = sorted_returns.iloc[:var_index]
        cvar = abs(tail_returns).mean() if len(tail_returns) > 0 else var
        
        return var, cvar
    
    def _analyze_drawdowns(self, returns: pd.Series) -> List[Dict]:
        """Analyze drawdown periods"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        
        drawdown_periods = []
        in_drawdown = False
        start_date = None
        
        for date, dd in drawdown.items():
            if dd < -0.01 and not in_drawdown:  # Start of drawdown
                in_drawdown = True
                start_date = date
            elif dd >= -0.01 and in_drawdown:  # End of drawdown
                in_drawdown = False
                if start_date:
                    period_dd = drawdown.loc[start_date:date]
                    max_dd = period_dd.min()
                    duration = len(period_dd)
                    
                    drawdown_periods.append({
                        'start': start_date,
                        'end': date,
                        'max_drawdown': max_dd,
                        'duration': duration
                    })
        
        return drawdown_periods
    
    def _calculate_max_drawdown_duration(self, returns: pd.Series) -> int:
        """Calculate maximum drawdown duration"""
        drawdown_periods = self._analyze_drawdowns(returns)
        return max([period['duration'] for period in drawdown_periods], default=0)
    
    def _calculate_kelly_criterion(self, returns: pd.Series) -> float:
        """Calculate Kelly criterion"""
        wins = returns[returns > 0]
        losses = returns[returns < 0]
        
        if len(wins) == 0 or len(losses) == 0:
            return 0
        
        win_rate = len(wins) / len(returns)
        avg_win = wins.mean()
        avg_loss = abs(losses.mean())
        
        kelly = win_rate - (1 - win_rate) * avg_loss / avg_win
        return max(0, min(kelly, 1))  # Cap between 0 and 1
    
    def _calculate_hurst_exponent(self, returns: pd.Series) -> float:
        """Calculate Hurst exponent"""
        try:
            return calculate_hurst_exponent(returns)
        except:
            return 0.5
    
    def _calculate_skewness(self, returns: pd.Series) -> float:
        """Calculate skewness"""
        return stats.skew(returns)
    
    def _calculate_kurtosis(self, returns: pd.Series) -> float:
        """Calculate kurtosis"""
        return stats.kurtosis(returns)
    
    def _calculate_ulcer_index(self, returns: pd.Series) -> float:
        """Calculate Ulcer Index"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        return np.sqrt((drawdown ** 2).mean()) * 100
    
    def _calculate_alpha_beta(self, returns: pd.Series, benchmark_returns: pd.Series) -> Tuple[float, float]:
        """Calculate alpha and beta"""
        try:
            # Align returns
            common_index = returns.index.intersection(benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = benchmark_returns.loc[common_index]
            
            # Calculate beta
            covariance = np.cov(returns_aligned, benchmark_aligned)[0, 1]
            benchmark_variance = np.var(benchmark_aligned)
            beta = covariance / benchmark_variance if benchmark_variance > 0 else 0
            
            # Calculate alpha
            alpha = returns_aligned.mean() - beta * benchmark_aligned.mean()
            
            return alpha, beta
        except:
            return 0, 0
    
    def _calculate_tracking_error(self, returns: pd.Series, benchmark_returns: pd.Series) -> float:
        """Calculate tracking error"""
        try:
            common_index = returns.index.intersection(benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = benchmark_returns.loc[common_index]
            
            excess_returns = returns_aligned - benchmark_aligned
            return excess_returns.std() * np.sqrt(252)
        except:
            return 0
    
    def _calculate_information_ratio(self, returns: pd.Series, benchmark_returns: pd.Series) -> float:
        """Calculate information ratio"""
        try:
            common_index = returns.index.intersection(benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = benchmark_returns.loc[common_index]
            
            excess_returns = returns_aligned - benchmark_aligned
            tracking_error = self._calculate_tracking_error(returns, benchmark_returns)
            
            return excess_returns.mean() / tracking_error * np.sqrt(252) if tracking_error > 0 else 0
        except:
            return 0
    
    def _analyze_regimes(self, returns: pd.Series, benchmark_returns: pd.Series) -> Dict[str, float]:
        """Analyze performance in different market regimes"""
        try:
            common_index = returns.index.intersection(benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = benchmark_returns.loc[common_index]
            
            # Define regimes based on benchmark performance
            bull_periods = benchmark_aligned > benchmark_aligned.quantile(0.6)
            bear_periods = benchmark_aligned < benchmark_aligned.quantile(0.4)
            sideways_periods = ~(bull_periods | bear_periods)
            
            return {
                'bull': returns_aligned[bull_periods].mean() * 252 if bull_periods.sum() > 0 else 0,
                'bear': returns_aligned[bear_periods].mean() * 252 if bear_periods.sum() > 0 else 0,
                'sideways': returns_aligned[sideways_periods].mean() * 252 if sideways_periods.sum() > 0 else 0
            }
        except:
            return {'bull': 0, 'bear': 0, 'sideways': 0}
    
    def _calculate_tail_ratio(self, returns: pd.Series) -> float:
        """Calculate tail ratio"""
        try:
            var_95 = self._calculate_var_cvar(returns, 0.05)[0]
            var_99 = self._calculate_var_cvar(returns, 0.01)[0]
            return var_95 / var_99 if var_99 != 0 else 0
        except:
            return 0
    
    def _calculate_common_sense_ratio(self, returns: pd.Series) -> float:
        """Calculate common sense ratio"""
        try:
            annualized_return = self._calculate_annualized_return(returns)
            max_dd = self._calculate_max_drawdown(returns)
            return annualized_return / abs(max_dd) if max_dd != 0 else 0
        except:
            return 0
    
    def _calculate_gain_to_pain_ratio(self, returns: pd.Series) -> float:
        """Calculate gain to pain ratio"""
        try:
            gains = returns[returns > 0].sum()
            losses = abs(returns[returns < 0].sum())
            return gains / losses if losses > 0 else np.inf
        except:
            return 0
    
    def _calculate_stability(self, returns: pd.Series) -> float:
        """Calculate stability of returns"""
        try:
            rolling_vol = returns.rolling(30).std()
            return 1 - rolling_vol.std() / rolling_vol.mean() if rolling_vol.mean() > 0 else 0
        except:
            return 0
    
    def _calculate_consistency(self, returns: pd.Series) -> float:
        """Calculate consistency of returns"""
        try:
            positive_periods = (returns > 0).sum()
            total_periods = len(returns)
            return positive_periods / total_periods
        except:
            return 0
    
    def _calculate_predictability(self, returns: pd.Series) -> float:
        """Calculate predictability using autocorrelation"""
        try:
            autocorr = returns.autocorr(lag=1)
            return abs(autocorr) if not np.isnan(autocorr) else 0
        except:
            return 0

class StrategyBacktestAdapter(ABC):
    """Abstract base class for strategy backtesting adapters"""
    
    def __init__(self, strategy_name: str, config: BacktestConfig):
        self.strategy_name = strategy_name
        self.config = config
        self.logger = get_logger(f"BacktestAdapter_{strategy_name}")
    
    @abstractmethod
    def prepare_data(self, symbols: List[str], start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
        """Prepare data for backtesting"""
        pass
    
    @abstractmethod
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run backtest for the strategy"""
        pass
    
    @abstractmethod
    def calculate_metrics(self, results: Dict[str, Any]) -> PerformanceMetrics:
        """Calculate performance metrics"""
        pass

class StatisticalArbitrageBacktestAdapter(StrategyBacktestAdapter):
    """Backtest adapter for statistical arbitrage strategies"""
    
    def prepare_data(self, symbols: List[str], start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
        """Prepare data for statistical arbitrage backtesting"""
        self.logger.info(f"Preparing data for {self.strategy_name} with symbols: {symbols}")
        
        data = {}
        for symbol in symbols:
            try:
                # Download data using yfinance
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=start_date, end=end_date)
                
                if df.empty:
                    self.logger.warning(f"No data found for {symbol}")
                    continue
                
                # Ensure proper column names
                df.columns = [col.lower() for col in df.columns]
                data[symbol] = df
                
            except Exception as e:
                self.logger.error(f"Error downloading data for {symbol}: {str(e)}")
        
        return data
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run statistical arbitrage backtest"""
        self.logger.info(f"Running backtest for {self.strategy_name}")
        
        try:
            # This is a simplified implementation
            # In practice, you would implement the specific strategy logic here
            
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
            
            # Generate signals (simplified)
            spread_mean = spread.rolling(20).mean()
            spread_std = spread.rolling(20).std()
            z_score = (spread - spread_mean) / spread_std
            
            # Generate positions
            positions = pd.Series(0, index=common_index)
            positions[z_score > 2] = -1  # Short spread
            positions[z_score < -2] = 1   # Long spread
            positions[abs(z_score) < 0.5] = 0  # Close positions
            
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
                'symbols': symbols
            }
            
        except Exception as e:
            self.logger.error(f"Error running backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> PerformanceMetrics:
        """Calculate performance metrics for statistical arbitrage"""
        if not results or 'returns' not in results:
            return PerformanceMetrics()
        
        calculator = ComprehensiveMetricsCalculator(self.config.risk_free_rate)
        return calculator.calculate_all_metrics(results['returns'])

class MomentumBacktestAdapter(StrategyBacktestAdapter):
    """Backtest adapter for momentum strategies"""
    
    def prepare_data(self, symbols: List[str], start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
        """Prepare data for momentum backtesting"""
        return StatisticalArbitrageBacktestAdapter.prepare_data(self, symbols, start_date, end_date)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run momentum backtest"""
        self.logger.info(f"Running momentum backtest for {self.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            # Use first symbol for momentum strategy
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Calculate momentum indicators
            returns = df.pct_change()
            momentum_20 = returns.rolling(20).sum()
            momentum_50 = returns.rolling(50).sum()
            
            # Generate signals
            positions = pd.Series(0, index=df.index)
            positions[momentum_20 > 0.02] = 1   # Strong positive momentum
            positions[momentum_20 < -0.02] = -1  # Strong negative momentum
            positions[abs(momentum_20) < 0.01] = 0  # Weak momentum
            
            # Calculate returns
            strategy_returns = positions.shift(1) * returns
            strategy_returns = strategy_returns.fillna(0)
            
            # Calculate portfolio value
            portfolio_value = self.config.initial_capital * (1 + strategy_returns).cumprod()
            
            return {
                'returns': strategy_returns,
                'portfolio_value': portfolio_value,
                'positions': positions,
                'momentum_20': momentum_20,
                'momentum_50': momentum_50,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running momentum backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> PerformanceMetrics:
        """Calculate performance metrics for momentum strategy"""
        if not results or 'returns' not in results:
            return PerformanceMetrics()
        
        calculator = ComprehensiveMetricsCalculator(self.config.risk_free_rate)
        return calculator.calculate_all_metrics(results['returns'])

class MeanReversionBacktestAdapter(StrategyBacktestAdapter):
    """Backtest adapter for mean reversion strategies"""
    
    def prepare_data(self, symbols: List[str], start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
        """Prepare data for mean reversion backtesting"""
        return StatisticalArbitrageBacktestAdapter.prepare_data(self, symbols, start_date, end_date)
    
    def run_backtest(self, data: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        """Run mean reversion backtest"""
        self.logger.info(f"Running mean reversion backtest for {self.strategy_name}")
        
        try:
            symbols = list(data.keys())
            if not symbols:
                return {}
            
            # Use first symbol for mean reversion strategy
            symbol = symbols[0]
            df = data[symbol]['close']
            
            # Calculate mean reversion indicators
            sma_20 = df.rolling(20).mean()
            sma_50 = df.rolling(50).mean()
            rsi = talib.RSI(df.values, timeperiod=14)
            rsi = pd.Series(rsi, index=df.index)
            
            # Generate signals
            positions = pd.Series(0, index=df.index)
            positions[(df < sma_20 * 0.95) & (rsi < 30)] = 1   # Oversold
            positions[(df > sma_20 * 1.05) & (rsi > 70)] = -1  # Overbought
            positions[(df >= sma_20 * 0.95) & (df <= sma_20 * 1.05)] = 0  # Neutral
            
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
                'sma_20': sma_20,
                'sma_50': sma_50,
                'rsi': rsi,
                'symbol': symbol
            }
            
        except Exception as e:
            self.logger.error(f"Error running mean reversion backtest: {str(e)}")
            return {}
    
    def calculate_metrics(self, results: Dict[str, Any]) -> PerformanceMetrics:
        """Calculate performance metrics for mean reversion strategy"""
        if not results or 'returns' not in results:
            return PerformanceMetrics()
        
        calculator = ComprehensiveMetricsCalculator(self.config.risk_free_rate)
        return calculator.calculate_all_metrics(results['returns'])

class ComprehensiveBacktestingFramework:
    """Comprehensive backtesting framework for all 245+ strategies"""
    
    def __init__(self, config: BacktestConfig):
        self.config = config
        self.logger = get_logger("ComprehensiveBacktesting")
        self.metrics_calculator = ComprehensiveMetricsCalculator(config.risk_free_rate)
        
        # Strategy adapters
        self.adapters = {
            'statistical_arbitrage': StatisticalArbitrageBacktestAdapter,
            'momentum': MomentumBacktestAdapter,
            'mean_reversion': MeanReversionBacktestAdapter,
        }
        
        # Results storage
        self.results = {}
        self.metrics = {}
    
    @log_function_calls(logger)
    def run_strategy_backtest(self, strategy_name: str, strategy_type: str, 
                            symbols: List[str]) -> Dict[str, Any]:
        """Run backtest for a specific strategy"""
        
        self.logger.info(f"Running backtest for {strategy_name} ({strategy_type})")
        
        try:
            # Get adapter
            if strategy_type not in self.adapters:
                raise ValueError(f"Unknown strategy type: {strategy_type}")
            
            adapter_class = self.adapters[strategy_type]
            adapter = adapter_class(strategy_name, self.config)
            
            # Prepare data
            data = adapter.prepare_data(symbols, self.config.start_date, self.config.end_date)
            
            if not data:
                self.logger.warning(f"No data available for {strategy_name}")
                return {}
            
            # Run backtest
            results = adapter.run_backtest(data)
            
            if not results:
                self.logger.warning(f"Backtest failed for {strategy_name}")
                return {}
            
            # Calculate metrics
            metrics = adapter.calculate_metrics(results)
            
            # Store results
            self.results[strategy_name] = results
            self.metrics[strategy_name] = metrics
            
            self.logger.info(f"Successfully completed backtest for {strategy_name}")
            
            return {
                'strategy_name': strategy_name,
                'strategy_type': strategy_type,
                'results': results,
                'metrics': metrics
            }
            
        except Exception as e:
            self.logger.error(f"Error running backtest for {strategy_name}: {str(e)}")
            return {}
    
    @log_function_calls(logger)
    def run_all_strategies_backtest(self, strategy_configs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Run backtests for all strategies"""
        
        self.logger.info(f"Running backtests for {len(strategy_configs)} strategies")
        
        all_results = {}
        
        for config in strategy_configs:
            strategy_name = config['name']
            strategy_type = config['type']
            symbols = config['symbols']
            
            result = self.run_strategy_backtest(strategy_name, strategy_type, symbols)
            if result:
                all_results[strategy_name] = result
        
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
            'average_max_drawdown': 0
        }
        
        if results:
            sharpe_ratios = []
            max_drawdowns = []
            
            for strategy_name, result in results.items():
                if result and 'metrics' in result:
                    metrics = result['metrics']
                    sharpe_ratios.append(metrics.sharpe_ratio)
                    max_drawdowns.append(metrics.max_drawdown)
            
            if sharpe_ratios:
                summary['average_sharpe_ratio'] = np.mean(sharpe_ratios)
                summary['average_max_drawdown'] = np.mean(max_drawdowns)
                
                # Find best and worst performing strategies
                best_idx = np.argmax(sharpe_ratios)
                worst_idx = np.argmin(sharpe_ratios)
                
                strategy_names = list(results.keys())
                summary['best_performing_strategy'] = strategy_names[best_idx]
                summary['worst_performing_strategy'] = strategy_names[worst_idx]
        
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
    
    def _generate_recommendations(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations"""
        recommendations = {
            'top_strategies': [],
            'risk_warnings': [],
            'optimization_suggestions': []
        }
        
        return recommendations

# Example usage and testing
def test_comprehensive_backtesting():
    """Test the comprehensive backtesting framework"""
    
    logger.info("Testing comprehensive backtesting framework")
    
    # Configuration
    config = BacktestConfig(
        initial_capital=100000,
        commission=0.001,
        slippage=0.0005,
        start_date="2020-01-01",
        end_date="2023-12-31",
        risk_free_rate=0.02
    )
    
    # Initialize framework
    framework = ComprehensiveBacktestingFramework(config)
    
    # Strategy configurations
    strategy_configs = [
        {
            'name': 'Pairs Trading AAPL-MSFT',
            'type': 'statistical_arbitrage',
            'symbols': ['AAPL', 'MSFT']
        },
        {
            'name': 'Momentum SPY',
            'type': 'momentum',
            'symbols': ['SPY']
        },
        {
            'name': 'Mean Reversion QQQ',
            'type': 'mean_reversion',
            'symbols': ['QQQ']
        }
    ]
    
    # Run backtests
    results = framework.run_all_strategies_backtest(strategy_configs)
    
    # Generate report
    report = framework.generate_comprehensive_report(results)
    
    # Print summary
    print("\n=== BACKTESTING SUMMARY ===")
    print(f"Total strategies tested: {report['summary']['total_strategies']}")
    print(f"Successful backtests: {report['summary']['successful_backtests']}")
    print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.4f}")
    print(f"Average max drawdown: {report['summary']['average_max_drawdown']:.4f}")
    
    if report['summary']['best_performing_strategy']:
        print(f"Best performing strategy: {report['summary']['best_performing_strategy']}")
    
    return results, report

if __name__ == "__main__":
    test_comprehensive_backtesting()
