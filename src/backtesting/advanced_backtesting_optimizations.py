# Advanced Backtesting Optimizations
# Production-ready backtesting with parallel processing, memory optimization, and advanced metrics

import asyncio
import multiprocessing as mp
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Any, Callable, Tuple, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import logging
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import threading
import time
import gc
import psutil
import memory_profiler
from functools import wraps
import warnings
warnings.filterwarnings('ignore')

class BacktestMode(Enum):
    """Backtesting mode enumeration"""
    SINGLE_THREAD = "single_thread"
    MULTI_THREAD = "multi_thread"
    MULTI_PROCESS = "multi_process"
    DISTRIBUTED = "distributed"

class OptimizationMethod(Enum):
    """Optimization method enumeration"""
    GRID_SEARCH = "grid_search"
    RANDOM_SEARCH = "random_search"
    BAYESIAN = "bayesian"
    GENETIC_ALGORITHM = "genetic_algorithm"
    PARTICLE_SWARM = "particle_swarm"

@dataclass
class BacktestConfig:
    """Backtesting configuration"""
    mode: BacktestMode = BacktestMode.MULTI_THREAD
    max_workers: int = mp.cpu_count()
    chunk_size: int = 1000
    memory_limit_gb: float = 8.0
    enable_caching: bool = True
    cache_size_mb: int = 100
    enable_profiling: bool = False
    optimization_method: OptimizationMethod = OptimizationMethod.GRID_SEARCH
    max_iterations: int = 1000
    early_stopping: bool = True
    parallel_strategies: bool = True
    parallel_parameters: bool = True

@dataclass
class BacktestResult:
    """Backtesting result"""
    strategy_name: str
    parameters: Dict[str, Any]
    start_date: datetime
    end_date: datetime
    total_return: float
    annualized_return: float
    volatility: float
    sharpe_ratio: float
    max_drawdown: float
    calmar_ratio: float
    sortino_ratio: float
    win_rate: float
    profit_factor: float
    total_trades: int
    execution_time: float
    memory_usage_mb: float
    additional_metrics: Dict[str, float] = field(default_factory=dict)

class MemoryOptimizer:
    """Memory optimization for backtesting"""
    
    def __init__(self, memory_limit_gb: float = 8.0):
        self.memory_limit_bytes = memory_limit_gb * 1024 ** 3
        self.logger = logging.getLogger("MemoryOptimizer")
        
        # Memory tracking
        self.memory_usage = []
        self.gc_threshold = 0.8  # Trigger GC at 80% memory usage
    
    def check_memory_usage(self) -> float:
        """Check current memory usage"""
        process = psutil.Process()
        memory_usage = process.memory_info().rss / 1024 ** 2  # MB
        self.memory_usage.append(memory_usage)
        
        # Trigger garbage collection if memory usage is high
        if memory_usage > self.memory_limit_bytes / 1024 ** 2 * self.gc_threshold:
            gc.collect()
            self.logger.info(f"Triggered garbage collection at {memory_usage:.2f} MB")
        
        return memory_usage
    
    def optimize_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Optimize DataFrame memory usage"""
        original_memory = df.memory_usage(deep=True).sum() / 1024 ** 2
        
        # Optimize data types
        for col in df.columns:
            if df[col].dtype == 'object':
                # Try to convert to category if low cardinality
                if df[col].nunique() / len(df) < 0.5:
                    df[col] = df[col].astype('category')
            elif df[col].dtype == 'int64':
                # Downcast integers
                if df[col].min() >= 0:
                    if df[col].max() < 255:
                        df[col] = df[col].astype('uint8')
                    elif df[col].max() < 65535:
                        df[col] = df[col].astype('uint16')
                    elif df[col].max() < 4294967295:
                        df[col] = df[col].astype('uint32')
                else:
                    if df[col].min() > -128 and df[col].max() < 127:
                        df[col] = df[col].astype('int8')
                    elif df[col].min() > -32768 and df[col].max() < 32767:
                        df[col] = df[col].astype('int16')
                    elif df[col].min() > -2147483648 and df[col].max() < 2147483647:
                        df[col] = df[col].astype('int32')
            elif df[col].dtype == 'float64':
                # Downcast floats
                df[col] = pd.to_numeric(df[col], downcast='float')
        
        optimized_memory = df.memory_usage(deep=True).sum() / 1024 ** 2
        reduction = (original_memory - optimized_memory) / original_memory * 100
        
        self.logger.info(f"DataFrame memory optimized: {reduction:.1f}% reduction")
        return df
    
    def chunk_dataframe(self, df: pd.DataFrame, chunk_size: int) -> List[pd.DataFrame]:
        """Split DataFrame into chunks"""
        chunks = []
        for i in range(0, len(df), chunk_size):
            chunk = df.iloc[i:i + chunk_size].copy()
            chunks.append(self.optimize_dataframe(chunk))
        return chunks

class ParallelBacktester:
    """Parallel backtesting engine"""
    
    def __init__(self, config: BacktestConfig):
        self.config = config
        self.logger = logging.getLogger("ParallelBacktester")
        self.memory_optimizer = MemoryOptimizer(config.memory_limit_gb)
        
        # Thread and process pools
        self.thread_pool = ThreadPoolExecutor(max_workers=config.max_workers)
        self.process_pool = ProcessPoolExecutor(max_workers=config.max_workers)
        
        # Caching
        self.cache: Dict[str, Any] = {}
        self.cache_hits = 0
        self.cache_misses = 0
    
    def backtest_strategy(self, strategy_func: Callable, data: pd.DataFrame,
                         parameters: Dict[str, Any], start_date: datetime,
                         end_date: datetime) -> BacktestResult:
        """Backtest a single strategy"""
        start_time = time.time()
        start_memory = self.memory_optimizer.check_memory_usage()
        
        try:
            # Filter data by date range
            mask = (data.index >= start_date) & (data.index <= end_date)
            filtered_data = data[mask].copy()
            
            # Optimize memory usage
            filtered_data = self.memory_optimizer.optimize_dataframe(filtered_data)
            
            # Run strategy
            if self.config.mode == BacktestMode.SINGLE_THREAD:
                result = self._run_strategy_single_thread(strategy_func, filtered_data, parameters)
            elif self.config.mode == BacktestMode.MULTI_THREAD:
                result = self._run_strategy_multi_thread(strategy_func, filtered_data, parameters)
            elif self.config.mode == BacktestMode.MULTI_PROCESS:
                result = self._run_strategy_multi_process(strategy_func, filtered_data, parameters)
            else:
                result = self._run_strategy_single_thread(strategy_func, filtered_data, parameters)
            
            # Calculate metrics
            metrics = self._calculate_metrics(result)
            
            # Record performance
            execution_time = time.time() - start_time
            end_memory = self.memory_optimizer.check_memory_usage()
            memory_usage = end_memory - start_memory
            
            return BacktestResult(
                strategy_name=strategy_func.__name__,
                parameters=parameters,
                start_date=start_date,
                end_date=end_date,
                execution_time=execution_time,
                memory_usage_mb=memory_usage,
                **metrics
            )
            
        except Exception as e:
            self.logger.error(f"Error backtesting strategy: {e}")
            raise
    
    def _run_strategy_single_thread(self, strategy_func: Callable, data: pd.DataFrame,
                                   parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Run strategy in single thread"""
        return strategy_func(data, parameters)
    
    def _run_strategy_multi_thread(self, strategy_func: Callable, data: pd.DataFrame,
                                  parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Run strategy with multi-threading"""
        # Split data into chunks
        chunks = self.memory_optimizer.chunk_dataframe(data, self.config.chunk_size)
        
        # Process chunks in parallel
        futures = []
        for chunk in chunks:
            future = self.thread_pool.submit(strategy_func, chunk, parameters)
            futures.append(future)
        
        # Collect results
        results = []
        for future in futures:
            result = future.result()
            results.append(result)
        
        # Combine results
        return self._combine_results(results)
    
    def _run_strategy_multi_process(self, strategy_func: Callable, data: pd.DataFrame,
                                  parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Run strategy with multi-processing"""
        # Split data into chunks
        chunks = self.memory_optimizer.chunk_dataframe(data, self.config.chunk_size)
        
        # Process chunks in parallel
        futures = []
        for chunk in chunks:
            future = self.process_pool.submit(strategy_func, chunk, parameters)
            futures.append(future)
        
        # Collect results
        results = []
        for future in futures:
            result = future.result()
            results.append(result)
        
        # Combine results
        return self._combine_results(results)
    
    def _combine_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine results from multiple chunks"""
        if not results:
            return {}
        
        combined = {}
        for key in results[0].keys():
            if isinstance(results[0][key], (int, float)):
                combined[key] = sum(r[key] for r in results)
            elif isinstance(results[0][key], list):
                combined[key] = []
                for r in results:
                    combined[key].extend(r[key])
            else:
                combined[key] = results[0][key]  # Take first result
        
        return combined
    
    def _calculate_metrics(self, result: Dict[str, Any]) -> Dict[str, float]:
        """Calculate performance metrics"""
        if 'returns' not in result:
            return {}
        
        returns = np.array(result['returns'])
        
        # Basic metrics
        total_return = (1 + returns).prod() - 1
        annualized_return = (1 + total_return) ** (252 / len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annualized_return / volatility if volatility > 0 else 0
        
        # Drawdown
        cumulative = (1 + returns).cumprod()
        running_max = np.maximum.accumulate(cumulative)
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        
        # Additional metrics
        calmar_ratio = annualized_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252) if len(downside_returns) > 0 else 0
        sortino_ratio = annualized_return / downside_volatility if downside_volatility > 0 else 0
        
        # Trade metrics
        trades = result.get('trades', [])
        total_trades = len(trades)
        winning_trades = sum(1 for trade in trades if trade.get('pnl', 0) > 0)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit factor
        gross_profit = sum(trade.get('pnl', 0) for trade in trades if trade.get('pnl', 0) > 0)
        gross_loss = abs(sum(trade.get('pnl', 0) for trade in trades if trade.get('pnl', 0) < 0))
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'calmar_ratio': calmar_ratio,
            'sortino_ratio': sortino_ratio,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': total_trades
        }
    
    def optimize_parameters(self, strategy_func: Callable, data: pd.DataFrame,
                          parameter_space: Dict[str, List[Any]], start_date: datetime,
                          end_date: datetime, optimization_metric: str = 'sharpe_ratio') -> Dict[str, Any]:
        """Optimize strategy parameters"""
        if self.config.optimization_method == OptimizationMethod.GRID_SEARCH:
            return self._grid_search_optimization(strategy_func, data, parameter_space,
                                                start_date, end_date, optimization_metric)
        elif self.config.optimization_method == OptimizationMethod.RANDOM_SEARCH:
            return self._random_search_optimization(strategy_func, data, parameter_space,
                                                  start_date, end_date, optimization_metric)
        else:
            return self._grid_search_optimization(strategy_func, data, parameter_space,
                                                start_date, end_date, optimization_metric)
    
    def _grid_search_optimization(self, strategy_func: Callable, data: pd.DataFrame,
                                 parameter_space: Dict[str, List[Any]], start_date: datetime,
                                 end_date: datetime, optimization_metric: str) -> Dict[str, Any]:
        """Grid search optimization"""
        import itertools
        
        # Generate parameter combinations
        param_names = list(parameter_space.keys())
        param_values = list(parameter_space.values())
        param_combinations = list(itertools.product(*param_values))
        
        # Limit combinations if too many
        if len(param_combinations) > self.config.max_iterations:
            param_combinations = param_combinations[:self.config.max_iterations]
        
        best_score = float('-inf')
        best_params = {}
        results = []
        
        # Test each combination
        for i, param_combo in enumerate(param_combinations):
            parameters = dict(zip(param_names, param_combo))
            
            try:
                result = self.backtest_strategy(strategy_func, data, parameters, start_date, end_date)
                score = getattr(result, optimization_metric, 0)
                
                results.append(result)
                
                if score > best_score:
                    best_score = score
                    best_params = parameters
                
                # Early stopping
                if self.config.early_stopping and i > 10:
                    recent_scores = [getattr(r, optimization_metric, 0) for r in results[-10:]]
                    if len(set(recent_scores)) == 1:  # No improvement
                        break
                
            except Exception as e:
                self.logger.warning(f"Error testing parameters {parameters}: {e}")
                continue
        
        self.logger.info(f"Grid search completed: {len(results)} combinations tested")
        return best_params
    
    def _random_search_optimization(self, strategy_func: Callable, data: pd.DataFrame,
                                  parameter_space: Dict[str, List[Any]], start_date: datetime,
                                  end_date: datetime, optimization_metric: str) -> Dict[str, Any]:
        """Random search optimization"""
        import random
        
        best_score = float('-inf')
        best_params = {}
        results = []
        
        # Test random combinations
        for i in range(self.config.max_iterations):
            parameters = {}
            for param_name, param_values in parameter_space.items():
                parameters[param_name] = random.choice(param_values)
            
            try:
                result = self.backtest_strategy(strategy_func, data, parameters, start_date, end_date)
                score = getattr(result, optimization_metric, 0)
                
                results.append(result)
                
                if score > best_score:
                    best_score = score
                    best_params = parameters
                
            except Exception as e:
                self.logger.warning(f"Error testing parameters {parameters}: {e}")
                continue
        
        self.logger.info(f"Random search completed: {len(results)} combinations tested")
        return best_params
    
    def batch_backtest(self, strategies: List[Callable], data: pd.DataFrame,
                      parameter_sets: List[Dict[str, Any]], start_date: datetime,
                      end_date: datetime) -> List[BacktestResult]:
        """Batch backtest multiple strategies"""
        if self.config.parallel_strategies:
            return self._parallel_batch_backtest(strategies, data, parameter_sets, start_date, end_date)
        else:
            return self._sequential_batch_backtest(strategies, data, parameter_sets, start_date, end_date)
    
    def _parallel_batch_backtest(self, strategies: List[Callable], data: pd.DataFrame,
                               parameter_sets: List[Dict[str, Any]], start_date: datetime,
                               end_date: datetime) -> List[BacktestResult]:
        """Parallel batch backtesting"""
        futures = []
        
        for strategy, parameters in zip(strategies, parameter_sets):
            future = self.thread_pool.submit(
                self.backtest_strategy, strategy, data, parameters, start_date, end_date
            )
            futures.append(future)
        
        results = []
        for future in futures:
            try:
                result = future.result()
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error in batch backtest: {e}")
        
        return results
    
    def _sequential_batch_backtest(self, strategies: List[Callable], data: pd.DataFrame,
                                 parameter_sets: List[Dict[str, Any]], start_date: datetime,
                                 end_date: datetime) -> List[BacktestResult]:
        """Sequential batch backtesting"""
        results = []
        
        for strategy, parameters in zip(strategies, parameter_sets):
            try:
                result = self.backtest_strategy(strategy, data, parameters, start_date, end_date)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error in batch backtest: {e}")
        
        return results
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get backtesting performance statistics"""
        return {
            'cache_hits': self.cache_hits,
            'cache_misses': self.cache_misses,
            'cache_hit_ratio': self.cache_hits / (self.cache_hits + self.cache_misses) if (self.cache_hits + self.cache_misses) > 0 else 0,
            'memory_usage_history': self.memory_optimizer.memory_usage,
            'avg_memory_usage': np.mean(self.memory_optimizer.memory_usage) if self.memory_optimizer.memory_usage else 0,
            'max_memory_usage': np.max(self.memory_optimizer.memory_usage) if self.memory_optimizer.memory_usage else 0
        }
    
    def cleanup(self):
        """Cleanup resources"""
        self.thread_pool.shutdown(wait=True)
        self.process_pool.shutdown(wait=True)
        self.logger.info("Parallel backtester cleaned up")

class AdvancedBacktester:
    """Advanced backtesting system with optimizations"""
    
    def __init__(self, config: BacktestConfig = None):
        self.config = config or BacktestConfig()
        self.logger = logging.getLogger("AdvancedBacktester")
        
        # Initialize components
        self.parallel_backtester = ParallelBacktester(self.config)
        
        # Results storage
        self.backtest_results: List[BacktestResult] = []
        
        # Performance tracking
        self.performance_stats = {
            'total_backtests': 0,
            'total_execution_time': 0.0,
            'avg_execution_time': 0.0,
            'total_memory_used': 0.0
        }
    
    def run_backtest(self, strategy_func: Callable, data: pd.DataFrame,
                    parameters: Dict[str, Any], start_date: datetime,
                    end_date: datetime) -> BacktestResult:
        """Run a single backtest"""
        result = self.parallel_backtester.backtest_strategy(
            strategy_func, data, parameters, start_date, end_date
        )
        
        # Update performance stats
        self.performance_stats['total_backtests'] += 1
        self.performance_stats['total_execution_time'] += result.execution_time
        self.performance_stats['total_memory_used'] += result.memory_usage_mb
        self.performance_stats['avg_execution_time'] = (
            self.performance_stats['total_execution_time'] / self.performance_stats['total_backtests']
        )
        
        # Store result
        self.backtest_results.append(result)
        
        return result
    
    def run_optimization(self, strategy_func: Callable, data: pd.DataFrame,
                        parameter_space: Dict[str, List[Any]], start_date: datetime,
                        end_date: datetime, optimization_metric: str = 'sharpe_ratio') -> Dict[str, Any]:
        """Run parameter optimization"""
        best_params = self.parallel_backtester.optimize_parameters(
            strategy_func, data, parameter_space, start_date, end_date, optimization_metric
        )
        
        # Run final backtest with best parameters
        final_result = self.run_backtest(strategy_func, data, best_params, start_date, end_date)
        
        return {
            'best_parameters': best_params,
            'best_result': final_result,
            'optimization_metric': optimization_metric
        }
    
    def compare_strategies(self, strategies: List[Callable], data: pd.DataFrame,
                         parameter_sets: List[Dict[str, Any]], start_date: datetime,
                         end_date: datetime) -> List[BacktestResult]:
        """Compare multiple strategies"""
        results = self.parallel_backtester.batch_backtest(
            strategies, data, parameter_sets, start_date, end_date
        )
        
        # Sort by Sharpe ratio
        results.sort(key=lambda x: x.sharpe_ratio, reverse=True)
        
        return results
    
    def get_summary_report(self) -> Dict[str, Any]:
        """Get comprehensive backtesting summary"""
        if not self.backtest_results:
            return {}
        
        # Calculate aggregate statistics
        total_returns = [r.total_return for r in self.backtest_results]
        sharpe_ratios = [r.sharpe_ratio for r in self.backtest_results]
        max_drawdowns = [r.max_drawdown for r in self.backtest_results]
        
        return {
            'total_backtests': len(self.backtest_results),
            'performance_summary': {
                'avg_total_return': np.mean(total_returns),
                'best_total_return': np.max(total_returns),
                'worst_total_return': np.min(total_returns),
                'avg_sharpe_ratio': np.mean(sharpe_ratios),
                'best_sharpe_ratio': np.max(sharpe_ratios),
                'avg_max_drawdown': np.mean(max_drawdowns),
                'worst_max_drawdown': np.min(max_drawdowns)
            },
            'execution_stats': self.performance_stats,
            'system_stats': self.parallel_backtester.get_performance_stats(),
            'top_strategies': [
                {
                    'strategy_name': r.strategy_name,
                    'sharpe_ratio': r.sharpe_ratio,
                    'total_return': r.total_return,
                    'max_drawdown': r.max_drawdown,
                    'parameters': r.parameters
                }
                for r in sorted(self.backtest_results, key=lambda x: x.sharpe_ratio, reverse=True)[:5]
            ]
        }
    
    def cleanup(self):
        """Cleanup resources"""
        self.parallel_backtester.cleanup()
        self.logger.info("Advanced backtester cleaned up")

# Global advanced backtester
advanced_backtester = AdvancedBacktester()

def get_advanced_backtester() -> AdvancedBacktester:
    """Get global advanced backtester"""
    return advanced_backtester

def run_optimized_backtest(strategy_func: Callable, data: pd.DataFrame,
                          parameters: Dict[str, Any], start_date: datetime,
                          end_date: datetime) -> BacktestResult:
    """Convenience function for optimized backtesting"""
    return advanced_backtester.run_backtest(strategy_func, data, parameters, start_date, end_date)

def optimize_strategy_parameters(strategy_func: Callable, data: pd.DataFrame,
                               parameter_space: Dict[str, List[Any]], start_date: datetime,
                               end_date: datetime, optimization_metric: str = 'sharpe_ratio') -> Dict[str, Any]:
    """Convenience function for parameter optimization"""
    return advanced_backtester.run_optimization(
        strategy_func, data, parameter_space, start_date, end_date, optimization_metric
    )
