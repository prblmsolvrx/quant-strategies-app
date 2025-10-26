# Enhanced Backtesting Framework
# Comprehensive backtesting system with advanced metrics, parallel processing, and optimization

import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union, Tuple, Callable
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
import json
import pickle
from pathlib import Path
import warnings
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import queue
from collections import defaultdict, deque
import multiprocessing as mp
from functools import partial
import itertools

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

# Import enhanced strategy framework
from ..strategies.enhanced_strategy_framework import EnhancedStrategyBase, StrategyConfig, StrategyMetrics, TradingSignal

warnings.filterwarnings('ignore')

class BacktestStatus(Enum):
    """Backtest execution status"""
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"
    CANCELLED = "CANCELLED"

class BacktestMode(Enum):
    """Backtest execution modes"""
    SINGLE = "SINGLE"
    PARALLEL = "PARALLEL"
    DISTRIBUTED = "DISTRIBUTED"
    OPTIMIZATION = "OPTIMIZATION"

@dataclass
class BacktestConfig:
    """Enhanced backtest configuration"""
    # Basic settings
    start_date: datetime
    end_date: datetime
    initial_capital: float = 100000.0
    commission: float = 0.001  # 0.1%
    slippage: float = 0.0005   # 0.05%
    
    # Data settings
    data_source: str = "yahoo"
    symbols: List[str] = field(default_factory=list)
    timeframe: str = "1d"
    data_frequency: str = "daily"
    
    # Execution settings
    mode: BacktestMode = BacktestMode.SINGLE
    max_workers: int = 4
    chunk_size: int = 1000
    enable_parallel: bool = True
    
    # Risk management
    max_position_size: float = 0.1  # 10% of portfolio
    max_leverage: float = 1.0
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    
    # Performance settings
    benchmark_symbol: str = "SPY"
    risk_free_rate: float = 0.02  # 2%
    
    # Advanced settings
    enable_walk_forward: bool = False
    walk_forward_periods: int = 12
    enable_monte_carlo: bool = False
    monte_carlo_runs: int = 1000
    
    # Optimization settings
    enable_optimization: bool = False
    optimization_method: str = "bayesian"
    parameter_ranges: Dict[str, Tuple[float, float]] = field(default_factory=dict)
    optimization_metric: str = "sharpe_ratio"
    
    # Monitoring and logging
    enable_detailed_logging: bool = True
    log_level: str = "INFO"
    save_results: bool = True
    results_directory: str = "backtest_results"
    
    def validate(self) -> bool:
        """Validate backtest configuration"""
        if self.start_date >= self.end_date:
            raise ValueError("Start date must be before end date")
        
        if self.initial_capital <= 0:
            raise ValueError("Initial capital must be positive")
        
        if self.commission < 0 or self.commission > 1:
            raise ValueError("Commission must be between 0 and 1")
        
        if self.slippage < 0 or self.slippage > 1:
            raise ValueError("Slippage must be between 0 and 1")
        
        if self.max_position_size <= 0 or self.max_position_size > 1:
            raise ValueError("Max position size must be between 0 and 1")
        
        return True

@dataclass
class BacktestResult:
    """Comprehensive backtest results"""
    # Basic metrics
    total_return: float = 0.0
    annualized_return: float = 0.0
    volatility: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    max_drawdown: float = 0.0
    
    # Advanced metrics
    information_ratio: float = 0.0
    omega_ratio: float = 0.0
    sterling_ratio: float = 0.0
    var_95: float = 0.0
    cvar_95: float = 0.0
    tail_ratio: float = 0.0
    
    # Trading metrics
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    profit_factor: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    avg_trade_duration: float = 0.0
    
    # Risk metrics
    beta: float = 0.0
    alpha: float = 0.0
    tracking_error: float = 0.0
    downside_deviation: float = 0.0
    upside_deviation: float = 0.0
    
    # Performance attribution
    factor_exposure: Dict[str, float] = field(default_factory=dict)
    sector_exposure: Dict[str, float] = field(default_factory=dict)
    country_exposure: Dict[str, float] = field(default_factory=dict)
    
    # Operational metrics
    execution_time: float = 0.0
    memory_usage: float = 0.0
    cpu_usage: float = 0.0
    error_count: int = 0
    error_rate: float = 0.0
    
    # Time series data
    equity_curve: pd.Series = field(default_factory=pd.Series)
    returns: pd.Series = field(default_factory=pd.Series)
    drawdowns: pd.Series = field(default_factory=pd.Series)
    positions: pd.DataFrame = field(default_factory=pd.DataFrame)
    trades: pd.DataFrame = field(default_factory=pd.DataFrame)
    
    # Benchmark comparison
    benchmark_returns: pd.Series = field(default_factory=pd.Series)
    excess_returns: pd.Series = field(default_factory=pd.Series)
    
    # Monte Carlo results (if enabled)
    monte_carlo_results: Dict[str, Any] = field(default_factory=dict)
    
    # Optimization results (if enabled)
    optimization_results: Dict[str, Any] = field(default_factory=dict)
    
    # Metadata
    config: BacktestConfig = field(default_factory=BacktestConfig)
    strategy_name: str = ""
    start_time: datetime = field(default_factory=datetime.now)
    end_time: datetime = field(default_factory=datetime.now)
    status: BacktestStatus = BacktestStatus.COMPLETED

class EnhancedBacktestEngine:
    """
    Enhanced backtesting engine with advanced features:
    - Parallel and distributed execution
    - Comprehensive performance metrics
    - Risk management and position sizing
    - Walk-forward analysis
    - Monte Carlo simulation
    - Parameter optimization
    - Real-time monitoring and progress tracking
    """
    
    def __init__(self, config: BacktestConfig):
        self.config = config
        self.config.validate()
        
        # Initialize logging
        self.logger = get_logger(f"BacktestEngine_{int(time.time())}")
        
        # Engine state
        self.status = BacktestStatus.INITIALIZING
        self.start_time = None
        self.progress = 0.0
        
        # Data management
        self.data = {}
        self.benchmark_data = None
        
        # Strategy management
        self.strategies = {}
        self.results = {}
        
        # Performance tracking
        self.performance_metrics = {}
        self.execution_stats = {}
        
        # Parallel execution
        self.executor = None
        self.futures = []
        
        # Monitoring
        self.monitoring_thread = None
        self.monitoring_active = False
        
        # Results storage
        self.results_directory = Path(self.config.results_directory)
        self.results_directory.mkdir(exist_ok=True)
        
        self.logger.info(f"Enhanced backtest engine initialized with config: {self.config}")
    
    def add_strategy(self, strategy: EnhancedStrategyBase, name: str = None):
        """Add strategy to backtest"""
        try:
            strategy_name = name or strategy.config.name
            self.strategies[strategy_name] = strategy
            self.logger.info(f"Strategy {strategy_name} added to backtest")
        except Exception as e:
            self.logger.error(f"Error adding strategy: {e}")
            raise
    
    def load_data(self, data_source: str = None):
        """Load market data for backtesting"""
        try:
            self.logger.info("Loading market data...")
            
            data_source = data_source or self.config.data_source
            
            if data_source == "yahoo":
                self._load_yahoo_data()
            elif data_source == "csv":
                self._load_csv_data()
            elif data_source == "database":
                self._load_database_data()
            else:
                raise ValueError(f"Unknown data source: {data_source}")
            
            # Load benchmark data
            if self.config.benchmark_symbol:
                self._load_benchmark_data()
            
            self.logger.info(f"Data loaded successfully for {len(self.data)} symbols")
            
        except Exception as e:
            self.logger.error(f"Error loading data: {e}")
            raise
    
    def _load_yahoo_data(self):
        """Load data from Yahoo Finance"""
        try:
            import yfinance as yf
            
            for symbol in self.config.symbols:
                ticker = yf.Ticker(symbol)
                data = ticker.history(
                    start=self.config.start_date,
                    end=self.config.end_date,
                    interval=self.config.timeframe
                )
                
                if not data.empty:
                    self.data[symbol] = data
                    self.logger.info(f"Loaded {len(data)} records for {symbol}")
                else:
                    self.logger.warning(f"No data found for {symbol}")
                    
        except Exception as e:
            self.logger.error(f"Error loading Yahoo data: {e}")
            raise
    
    def _load_csv_data(self):
        """Load data from CSV files"""
        try:
            for symbol in self.config.symbols:
                filepath = f"data/{symbol}.csv"
                if Path(filepath).exists():
                    data = pd.read_csv(filepath, index_col=0, parse_dates=True)
                    data = data.loc[self.config.start_date:self.config.end_date]
                    
                    if not data.empty:
                        self.data[symbol] = data
                        self.logger.info(f"Loaded {len(data)} records for {symbol}")
                    else:
                        self.logger.warning(f"No data found for {symbol}")
                else:
                    self.logger.warning(f"CSV file not found: {filepath}")
                    
        except Exception as e:
            self.logger.error(f"Error loading CSV data: {e}")
            raise
    
    def _load_database_data(self):
        """Load data from database"""
        # Placeholder for database loading
        self.logger.info("Database data loading not implemented yet")
    
    def _load_benchmark_data(self):
        """Load benchmark data"""
        try:
            import yfinance as yf
            
            ticker = yf.Ticker(self.config.benchmark_symbol)
            data = ticker.history(
                start=self.config.start_date,
                end=self.config.end_date,
                interval=self.config.timeframe
            )
            
            if not data.empty:
                self.benchmark_data = data
                self.logger.info(f"Loaded benchmark data for {self.config.benchmark_symbol}")
            else:
                self.logger.warning(f"No benchmark data found for {self.config.benchmark_symbol}")
                
        except Exception as e:
            self.logger.error(f"Error loading benchmark data: {e}")
    
    def run_backtest(self, strategy_name: str = None) -> BacktestResult:
        """Run backtest for specified strategy or all strategies"""
        try:
            self.status = BacktestStatus.RUNNING
            self.start_time = datetime.now()
            
            if strategy_name:
                return self._run_single_backtest(strategy_name)
            else:
                return self._run_all_backtests()
                
        except Exception as e:
            self.status = BacktestStatus.ERROR
            self.logger.error(f"Backtest failed: {e}")
            raise
    
    def _run_single_backtest(self, strategy_name: str) -> BacktestResult:
        """Run backtest for a single strategy"""
        try:
            if strategy_name not in self.strategies:
                raise ValueError(f"Strategy {strategy_name} not found")
            
            strategy = self.strategies[strategy_name]
            self.logger.info(f"Running backtest for strategy: {strategy_name}")
            
            # Initialize result
            result = BacktestResult(
                config=self.config,
                strategy_name=strategy_name,
                start_time=self.start_time
            )
            
            # Run backtest based on mode
            if self.config.mode == BacktestMode.SINGLE:
                result = self._run_sequential_backtest(strategy, result)
            elif self.config.mode == BacktestMode.PARALLEL:
                result = self._run_parallel_backtest(strategy, result)
            elif self.config.mode == BacktestMode.OPTIMIZATION:
                result = self._run_optimization_backtest(strategy, result)
            else:
                raise ValueError(f"Unknown backtest mode: {self.config.mode}")
            
            # Calculate final metrics
            result = self._calculate_final_metrics(result)
            
            # Save results
            if self.config.save_results:
                self._save_results(result)
            
            self.results[strategy_name] = result
            self.status = BacktestStatus.COMPLETED
            result.end_time = datetime.now()
            
            self.logger.info(f"Backtest completed for {strategy_name}")
            return result
            
        except Exception as e:
            self.logger.error(f"Single backtest failed: {e}")
            raise
    
    def _run_sequential_backtest(self, strategy: EnhancedStrategyBase, result: BacktestResult) -> BacktestResult:
        """Run sequential backtest"""
        try:
            # Initialize portfolio
            portfolio_value = self.config.initial_capital
            cash_balance = self.config.initial_capital
            positions = {}
            
            # Prepare data
            all_dates = set()
            for symbol_data in self.data.values():
                all_dates.update(symbol_data.index)
            
            all_dates = sorted(all_dates)
            
            # Run backtest
            for i, date in enumerate(all_dates):
                # Update progress
                self.progress = i / len(all_dates)
                
                # Get data for current date
                current_data = {}
                for symbol, data in self.data.items():
                    if date in data.index:
                        current_data[symbol] = data.loc[date]
                
                if not current_data:
                    continue
                
                # Create DataFrame for strategy
                data_df = pd.DataFrame(current_data).T
                
                # Generate signals
                signals = strategy.process_data(data_df)
                
                # Process signals
                for signal in signals:
                    # Calculate position size
                    position_size = strategy.calculate_position_size(signal, signal.price or 0)
                    
                    # Update positions
                    if signal.symbol not in positions:
                        positions[signal.symbol] = 0.0
                    
                    if signal.signal_type.value == "BUY":
                        positions[signal.symbol] += position_size
                        cash_balance -= position_size * (signal.price or 0)
                    elif signal.signal_type.value == "SELL":
                        positions[signal.symbol] -= position_size
                        cash_balance += position_size * (signal.price or 0)
                
                # Calculate portfolio value
                portfolio_value = cash_balance
                for symbol, position in positions.items():
                    if symbol in current_data:
                        portfolio_value += position * current_data[symbol]['Close']
                
                # Store results
                result.equity_curve[date] = portfolio_value
                result.positions[date] = positions.copy()
            
            return result
            
        except Exception as e:
            self.logger.error(f"Sequential backtest failed: {e}")
            raise
    
    def _run_parallel_backtest(self, strategy: EnhancedStrategyBase, result: BacktestResult) -> BacktestResult:
        """Run parallel backtest using multiprocessing"""
        try:
            # Split data into chunks
            chunks = self._split_data_into_chunks()
            
            # Create process pool
            with ProcessPoolExecutor(max_workers=self.config.max_workers) as executor:
                # Submit chunks
                futures = []
                for i, chunk in enumerate(chunks):
                    future = executor.submit(self._process_chunk, strategy, chunk, i)
                    futures.append(future)
                
                # Collect results
                chunk_results = []
                for future in futures:
                    chunk_result = future.result()
                    chunk_results.append(chunk_result)
            
            # Combine results
            result = self._combine_chunk_results(chunk_results, result)
            
            return result
            
        except Exception as e:
            self.logger.error(f"Parallel backtest failed: {e}")
            raise
    
    def _run_optimization_backtest(self, strategy: EnhancedStrategyBase, result: BacktestResult) -> BacktestResult:
        """Run optimization backtest"""
        try:
            if not self.config.enable_optimization:
                raise ValueError("Optimization not enabled")
            
            # Get parameter ranges
            parameter_ranges = self.config.parameter_ranges
            
            if self.config.optimization_method == "bayesian":
                best_params = self._bayesian_optimization(strategy, parameter_ranges)
            elif self.config.optimization_method == "grid":
                best_params = self._grid_optimization(strategy, parameter_ranges)
            elif self.config.optimization_method == "random":
                best_params = self._random_optimization(strategy, parameter_ranges)
            else:
                raise ValueError(f"Unknown optimization method: {self.config.optimization_method}")
            
            # Run backtest with best parameters
            strategy.config.parameters.update(best_params)
            result = self._run_sequential_backtest(strategy, result)
            
            # Store optimization results
            result.optimization_results = {
                'method': self.config.optimization_method,
                'best_parameters': best_params,
                'parameter_ranges': parameter_ranges
            }
            
            return result
            
        except Exception as e:
            self.logger.error(f"Optimization backtest failed: {e}")
            raise
    
    def _split_data_into_chunks(self) -> List[Dict[str, pd.DataFrame]]:
        """Split data into chunks for parallel processing"""
        try:
            chunks = []
            all_dates = sorted(set().union(*[data.index for data in self.data.values()]))
            
            chunk_size = len(all_dates) // self.config.max_workers
            if chunk_size < 1:
                chunk_size = 1
            
            for i in range(0, len(all_dates), chunk_size):
                chunk_dates = all_dates[i:i + chunk_size]
                chunk_data = {}
                
                for symbol, data in self.data.items():
                    chunk_data[symbol] = data.loc[chunk_dates]
                
                chunks.append(chunk_data)
            
            return chunks
            
        except Exception as e:
            self.logger.error(f"Error splitting data into chunks: {e}")
            return []
    
    def _process_chunk(self, strategy: EnhancedStrategyBase, chunk_data: Dict[str, pd.DataFrame], chunk_id: int) -> Dict[str, Any]:
        """Process a single chunk of data"""
        try:
            # This would be implemented to process a chunk of data
            # and return results for that chunk
            return {
                'chunk_id': chunk_id,
                'equity_curve': pd.Series(),
                'positions': pd.DataFrame(),
                'trades': pd.DataFrame()
            }
            
        except Exception as e:
            self.logger.error(f"Error processing chunk {chunk_id}: {e}")
            return {}
    
    def _combine_chunk_results(self, chunk_results: List[Dict[str, Any]], result: BacktestResult) -> BacktestResult:
        """Combine results from multiple chunks"""
        try:
            # Combine equity curves
            equity_curves = []
            for chunk_result in chunk_results:
                if 'equity_curve' in chunk_result:
                    equity_curves.append(chunk_result['equity_curve'])
            
            if equity_curves:
                result.equity_curve = pd.concat(equity_curves).sort_index()
            
            # Combine positions
            positions_list = []
            for chunk_result in chunk_results:
                if 'positions' in chunk_result:
                    positions_list.append(chunk_result['positions'])
            
            if positions_list:
                result.positions = pd.concat(positions_list).sort_index()
            
            # Combine trades
            trades_list = []
            for chunk_result in chunk_results:
                if 'trades' in chunk_result:
                    trades_list.append(chunk_result['trades'])
            
            if trades_list:
                result.trades = pd.concat(trades_list).sort_index()
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error combining chunk results: {e}")
            return result
    
    def _bayesian_optimization(self, strategy: EnhancedStrategyBase, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Bayesian optimization implementation"""
        # Placeholder for Bayesian optimization
        # This would use libraries like scikit-optimize or optuna
        self.logger.info("Bayesian optimization not implemented yet")
        return {}
    
    def _grid_optimization(self, strategy: EnhancedStrategyBase, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Grid search optimization implementation"""
        try:
            best_params = {}
            best_metric = float('-inf')
            
            # Generate parameter combinations
            param_names = list(parameter_ranges.keys())
            param_values = [parameter_ranges[name] for name in param_names]
            
            for combination in itertools.product(*param_values):
                params = dict(zip(param_names, combination))
                
                # Update strategy parameters
                strategy.config.parameters.update(params)
                
                # Run backtest
                result = self._run_sequential_backtest(strategy, BacktestResult())
                
                # Calculate metric
                metric = self._calculate_optimization_metric(result)
                
                if metric > best_metric:
                    best_metric = metric
                    best_params = params.copy()
            
            self.logger.info(f"Grid optimization completed. Best metric: {best_metric}")
            return best_params
            
        except Exception as e:
            self.logger.error(f"Grid optimization failed: {e}")
            return {}
    
    def _random_optimization(self, strategy: EnhancedStrategyBase, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Random search optimization implementation"""
        try:
            best_params = {}
            best_metric = float('-inf')
            
            # Random search
            for _ in range(100):  # 100 random combinations
                params = {}
                for name, (min_val, max_val) in parameter_ranges.items():
                    params[name] = np.random.uniform(min_val, max_val)
                
                # Update strategy parameters
                strategy.config.parameters.update(params)
                
                # Run backtest
                result = self._run_sequential_backtest(strategy, BacktestResult())
                
                # Calculate metric
                metric = self._calculate_optimization_metric(result)
                
                if metric > best_metric:
                    best_metric = metric
                    best_params = params.copy()
            
            self.logger.info(f"Random optimization completed. Best metric: {best_metric}")
            return best_params
            
        except Exception as e:
            self.logger.error(f"Random optimization failed: {e}")
            return {}
    
    def _calculate_optimization_metric(self, result: BacktestResult) -> float:
        """Calculate optimization metric"""
        try:
            metric_name = self.config.optimization_metric
            
            if metric_name == "sharpe_ratio":
                return result.sharpe_ratio
            elif metric_name == "total_return":
                return result.total_return
            elif metric_name == "calmar_ratio":
                return result.calmar_ratio
            elif metric_name == "sortino_ratio":
                return result.sortino_ratio
            else:
                return result.sharpe_ratio  # Default
                
        except Exception as e:
            self.logger.error(f"Error calculating optimization metric: {e}")
            return 0.0
    
    def _calculate_final_metrics(self, result: BacktestResult) -> BacktestResult:
        """Calculate final performance metrics"""
        try:
            if result.equity_curve.empty:
                return result
            
            # Calculate returns
            result.returns = result.equity_curve.pct_change().dropna()
            
            # Calculate basic metrics
            result.total_return = (result.equity_curve.iloc[-1] / result.equity_curve.iloc[0]) - 1
            
            # Annualized return
            years = (result.equity_curve.index[-1] - result.equity_curve.index[0]).days / 365.25
            result.annualized_return = (1 + result.total_return) ** (1 / years) - 1
            
            # Volatility
            result.volatility = result.returns.std() * np.sqrt(252)
            
            # Sharpe ratio
            excess_returns = result.returns - self.config.risk_free_rate / 252
            result.sharpe_ratio = excess_returns.mean() / excess_returns.std() * np.sqrt(252)
            
            # Sortino ratio
            downside_returns = result.returns[result.returns < 0]
            result.downside_deviation = downside_returns.std() * np.sqrt(252)
            result.sortino_ratio = excess_returns.mean() / result.downside_deviation * np.sqrt(252)
            
            # Maximum drawdown
            cumulative = (1 + result.returns).cumprod()
            running_max = cumulative.expanding().max()
            drawdown = (cumulative - running_max) / running_max
            result.max_drawdown = drawdown.min()
            
            # Calmar ratio
            result.calmar_ratio = result.annualized_return / abs(result.max_drawdown)
            
            # VaR and CVaR
            result.var_95 = np.percentile(result.returns, 5)
            result.cvar_95 = result.returns[result.returns <= result.var_95].mean()
            
            # Benchmark comparison
            if self.benchmark_data is not None:
                benchmark_returns = self.benchmark_data['Close'].pct_change().dropna()
                result.benchmark_returns = benchmark_returns
                result.excess_returns = result.returns - benchmark_returns
                
                # Beta and Alpha
                covariance = np.cov(result.returns, benchmark_returns)[0, 1]
                benchmark_variance = np.var(benchmark_returns)
                result.beta = covariance / benchmark_variance
                result.alpha = result.annualized_return - (self.config.risk_free_rate + result.beta * (benchmark_returns.mean() * 252 - self.config.risk_free_rate))
                
                # Information ratio
                result.information_ratio = result.excess_returns.mean() / result.excess_returns.std() * np.sqrt(252)
            
            # Trading metrics
            if not result.trades.empty:
                result.total_trades = len(result.trades)
                winning_trades = result.trades[result.trades['pnl'] > 0]
                losing_trades = result.trades[result.trades['pnl'] < 0]
                
                result.winning_trades = len(winning_trades)
                result.losing_trades = len(losing_trades)
                result.win_rate = result.winning_trades / result.total_trades if result.total_trades > 0 else 0
                
                if not winning_trades.empty:
                    result.avg_win = winning_trades['pnl'].mean()
                    result.largest_win = winning_trades['pnl'].max()
                
                if not losing_trades.empty:
                    result.avg_loss = losing_trades['pnl'].mean()
                    result.largest_loss = losing_trades['pnl'].min()
                
                result.profit_factor = abs(winning_trades['pnl'].sum() / losing_trades['pnl'].sum()) if not losing_trades.empty else float('inf')
            
            return result
            
        except Exception as e:
            self.logger.error(f"Error calculating final metrics: {e}")
            return result
    
    def _save_results(self, result: BacktestResult):
        """Save backtest results to file"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{result.strategy_name}_{timestamp}.pkl"
            filepath = self.results_directory / filename
            
            with open(filepath, 'wb') as f:
                pickle.dump(result, f)
            
            self.logger.info(f"Results saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving results: {e}")
    
    def run_walk_forward_analysis(self, strategy: EnhancedStrategyBase) -> Dict[str, Any]:
        """Run walk-forward analysis"""
        try:
            if not self.config.enable_walk_forward:
                raise ValueError("Walk-forward analysis not enabled")
            
            self.logger.info("Starting walk-forward analysis...")
            
            # Calculate period length
            total_days = (self.config.end_date - self.config.start_date).days
            period_length = total_days // self.config.walk_forward_periods
            
            results = {}
            
            for i in range(self.config.walk_forward_periods):
                # Calculate period dates
                period_start = self.config.start_date + timedelta(days=i * period_length)
                period_end = period_start + timedelta(days=period_length)
                
                if period_end > self.config.end_date:
                    period_end = self.config.end_date
                
                # Create period config
                period_config = BacktestConfig(
                    start_date=period_start,
                    end_date=period_end,
                    initial_capital=self.config.initial_capital,
                    commission=self.config.commission,
                    slippage=self.config.slippage,
                    symbols=self.config.symbols,
                    benchmark_symbol=self.config.benchmark_symbol,
                    risk_free_rate=self.config.risk_free_rate
                )
                
                # Create period engine
                period_engine = EnhancedBacktestEngine(period_config)
                period_engine.data = self.data
                period_engine.benchmark_data = self.benchmark_data
                period_engine.add_strategy(strategy, f"{strategy.config.name}_period_{i}")
                
                # Run period backtest
                period_result = period_engine.run_backtest()
                results[f"period_{i}"] = period_result
                
                self.logger.info(f"Walk-forward period {i} completed")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Walk-forward analysis failed: {e}")
            return {}
    
    def run_monte_carlo_simulation(self, strategy: EnhancedStrategyBase, n_runs: int = None) -> Dict[str, Any]:
        """Run Monte Carlo simulation"""
        try:
            if not self.config.enable_monte_carlo:
                raise ValueError("Monte Carlo simulation not enabled")
            
            n_runs = n_runs or self.config.monte_carlo_runs
            self.logger.info(f"Starting Monte Carlo simulation with {n_runs} runs...")
            
            results = []
            
            for i in range(n_runs):
                # Create randomized data
                randomized_data = self._randomize_data()
                
                # Create temporary engine
                temp_engine = EnhancedBacktestEngine(self.config)
                temp_engine.data = randomized_data
                temp_engine.benchmark_data = self.benchmark_data
                temp_engine.add_strategy(strategy, f"{strategy.config.name}_mc_{i}")
                
                # Run backtest
                result = temp_engine.run_backtest()
                results.append(result)
                
                if i % 100 == 0:
                    self.logger.info(f"Monte Carlo run {i} completed")
            
            # Analyze results
            monte_carlo_results = self._analyze_monte_carlo_results(results)
            
            return monte_carlo_results
            
        except Exception as e:
            self.logger.error(f"Monte Carlo simulation failed: {e}")
            return {}
    
    def _randomize_data(self) -> Dict[str, pd.DataFrame]:
        """Randomize data for Monte Carlo simulation"""
        try:
            randomized_data = {}
            
            for symbol, data in self.data.items():
                # Bootstrap sample the returns
                returns = data['Close'].pct_change().dropna()
                randomized_returns = np.random.choice(returns, size=len(returns), replace=True)
                
                # Reconstruct price series
                randomized_prices = [data['Close'].iloc[0]]
                for ret in randomized_returns:
                    randomized_prices.append(randomized_prices[-1] * (1 + ret))
                
                # Create new DataFrame
                randomized_data[symbol] = data.copy()
                randomized_data[symbol]['Close'] = randomized_prices
                
                # Update other columns based on Close
                randomized_data[symbol]['Open'] = randomized_data[symbol]['Close'].shift(1).fillna(randomized_data[symbol]['Close'])
                randomized_data[symbol]['High'] = randomized_data[symbol]['Close'] * np.random.uniform(1.0, 1.02, len(randomized_data[symbol]))
                randomized_data[symbol]['Low'] = randomized_data[symbol]['Close'] * np.random.uniform(0.98, 1.0, len(randomized_data[symbol]))
                randomized_data[symbol]['Volume'] = data['Volume']
            
            return randomized_data
            
        except Exception as e:
            self.logger.error(f"Error randomizing data: {e}")
            return self.data
    
    def _analyze_monte_carlo_results(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Analyze Monte Carlo simulation results"""
        try:
            # Extract metrics
            total_returns = [r.total_return for r in results]
            sharpe_ratios = [r.sharpe_ratio for r in results]
            max_drawdowns = [r.max_drawdown for r in results]
            
            # Calculate statistics
            analysis = {
                'n_runs': len(results),
                'total_return': {
                    'mean': np.mean(total_returns),
                    'std': np.std(total_returns),
                    'min': np.min(total_returns),
                    'max': np.max(total_returns),
                    'percentile_5': np.percentile(total_returns, 5),
                    'percentile_95': np.percentile(total_returns, 95)
                },
                'sharpe_ratio': {
                    'mean': np.mean(sharpe_ratios),
                    'std': np.std(sharpe_ratios),
                    'min': np.min(sharpe_ratios),
                    'max': np.max(sharpe_ratios),
                    'percentile_5': np.percentile(sharpe_ratios, 5),
                    'percentile_95': np.percentile(sharpe_ratios, 95)
                },
                'max_drawdown': {
                    'mean': np.mean(max_drawdowns),
                    'std': np.std(max_drawdowns),
                    'min': np.min(max_drawdowns),
                    'max': np.max(max_drawdowns),
                    'percentile_5': np.percentile(max_drawdowns, 5),
                    'percentile_95': np.percentile(max_drawdowns, 95)
                }
            }
            
            return analysis
            
        except Exception as e:
            self.logger.error(f"Error analyzing Monte Carlo results: {e}")
            return {}
    
    def get_progress(self) -> float:
        """Get current backtest progress"""
        return self.progress
    
    def get_status(self) -> BacktestStatus:
        """Get current backtest status"""
        return self.status
    
    def cancel(self):
        """Cancel running backtest"""
        try:
            self.status = BacktestStatus.CANCELLED
            
            # Cancel futures
            for future in self.futures:
                future.cancel()
            
            # Stop monitoring
            self.monitoring_active = False
            
            self.logger.info("Backtest cancelled")
            
        except Exception as e:
            self.logger.error(f"Error cancelling backtest: {e}")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        if self.executor:
            self.executor.shutdown(wait=True)
        
        if exc_type:
            self.logger.error(f"Backtest engine exited with error: {exc_val}")

# Export main classes
__all__ = [
    'EnhancedBacktestEngine',
    'BacktestConfig',
    'BacktestResult',
    'BacktestStatus',
    'BacktestMode'
]
