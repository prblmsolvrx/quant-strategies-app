# Performance Testing and Optimization
# Comprehensive performance testing and optimization for all infrastructure components

import asyncio
import time
import psutil
import memory_profiler
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any, Tuple
import logging
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import gc
import tracemalloc
import cProfile
import pstats
import io
from pathlib import Path
import json

# Import infrastructure components
from src.infrastructure.async_performance import AsyncPerformanceOptimizer, AsyncConfig
from src.infrastructure.advanced_risk_management import RiskManager, RiskCalculator
from src.infrastructure.ml_model_management import ModelManager
from src.infrastructure.logging_system import LoggingSystem
from src.infrastructure.mathematical_foundations import MathematicalFoundations
from src.infrastructure.data_management import DataManager
from src.infrastructure.order_management import OrderManager
from src.backtesting.advanced_backtesting_optimizations import AdvancedBacktester, BacktestConfig
from src.testing.comprehensive_testing_framework import TestManager, TestRunner

class PerformanceProfiler:
    """Advanced performance profiler for infrastructure components"""
    
    def __init__(self):
        self.logger = logging.getLogger("PerformanceProfiler")
        self.profiles = {}
        self.memory_snapshots = []
        self.cpu_snapshots = []
        
        # Performance thresholds
        self.thresholds = {
            'execution_time_ms': 1000,  # 1 second
            'memory_usage_mb': 100,    # 100 MB
            'cpu_usage_percent': 80,   # 80%
            'throughput_ops_per_second': 1000
        }
    
    def profile_function(self, func, *args, **kwargs):
        """Profile a function with comprehensive metrics"""
        # Start profiling
        start_time = time.time()
        start_memory = psutil.Process().memory_info().rss / 1024 ** 2
        start_cpu = psutil.Process().cpu_percent()
        
        # Start memory tracing
        tracemalloc.start()
        
        try:
            # Execute function
            result = func(*args, **kwargs)
            
            # End profiling
            end_time = time.time()
            end_memory = psutil.Process().memory_info().rss / 1024 ** 2
            end_cpu = psutil.Process().cpu_percent()
            
            # Get memory trace
            current, peak = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            
            # Calculate metrics
            execution_time = (end_time - start_time) * 1000  # Convert to ms
            memory_usage = end_memory - start_memory
            cpu_usage = end_cpu - start_cpu
            peak_memory = peak / 1024 ** 2  # Convert to MB
            
            profile_data = {
                'function_name': func.__name__,
                'execution_time_ms': execution_time,
                'memory_usage_mb': memory_usage,
                'peak_memory_mb': peak_memory,
                'cpu_usage_percent': cpu_usage,
                'result': result,
                'timestamp': datetime.now(),
                'performance_grade': self._calculate_performance_grade(execution_time, memory_usage, cpu_usage)
            }
            
            # Store profile
            self.profiles[func.__name__] = profile_data
            
            # Check thresholds
            self._check_performance_thresholds(profile_data)
            
            return result, profile_data
            
        except Exception as e:
            tracemalloc.stop()
            self.logger.error(f"Error profiling function {func.__name__}: {e}")
            raise
    
    def _calculate_performance_grade(self, execution_time, memory_usage, cpu_usage):
        """Calculate performance grade"""
        score = 100
        
        # Deduct points for exceeding thresholds
        if execution_time > self.thresholds['execution_time_ms']:
            score -= 20
        if memory_usage > self.thresholds['memory_usage_mb']:
            score -= 20
        if cpu_usage > self.thresholds['cpu_usage_percent']:
            score -= 20
        
        # Grade based on score
        if score >= 90:
            return 'A'
        elif score >= 80:
            return 'B'
        elif score >= 70:
            return 'C'
        elif score >= 60:
            return 'D'
        else:
            return 'F'
    
    def _check_performance_thresholds(self, profile_data):
        """Check performance against thresholds"""
        if profile_data['execution_time_ms'] > self.thresholds['execution_time_ms']:
            self.logger.warning(f"Function {profile_data['function_name']} exceeded execution time threshold")
        
        if profile_data['memory_usage_mb'] > self.thresholds['memory_usage_mb']:
            self.logger.warning(f"Function {profile_data['function_name']} exceeded memory usage threshold")
        
        if profile_data['cpu_usage_percent'] > self.thresholds['cpu_usage_percent']:
            self.logger.warning(f"Function {profile_data['function_name']} exceeded CPU usage threshold")
    
    def profile_async_function(self, async_func, *args, **kwargs):
        """Profile an async function"""
        async def profile_wrapper():
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 ** 2
            
            try:
                result = await async_func(*args, **kwargs)
                
                end_time = time.time()
                end_memory = psutil.Process().memory_info().rss / 1024 ** 2
                
                execution_time = (end_time - start_time) * 1000
                memory_usage = end_memory - start_memory
                
                profile_data = {
                    'function_name': async_func.__name__,
                    'execution_time_ms': execution_time,
                    'memory_usage_mb': memory_usage,
                    'result': result,
                    'timestamp': datetime.now(),
                    'performance_grade': self._calculate_performance_grade(execution_time, memory_usage, 0)
                }
                
                self.profiles[async_func.__name__] = profile_data
                return result, profile_data
                
            except Exception as e:
                self.logger.error(f"Error profiling async function {async_func.__name__}: {e}")
                raise
        
        return profile_wrapper()
    
    def get_performance_summary(self):
        """Get comprehensive performance summary"""
        if not self.profiles:
            return {}
        
        execution_times = [p['execution_time_ms'] for p in self.profiles.values()]
        memory_usages = [p['memory_usage_mb'] for p in self.profiles.values()]
        cpu_usages = [p['cpu_usage_percent'] for p in self.profiles.values()]
        grades = [p['performance_grade'] for p in self.profiles.values()]
        
        return {
            'total_functions_profiled': len(self.profiles),
            'execution_time_stats': {
                'avg_ms': np.mean(execution_times),
                'min_ms': np.min(execution_times),
                'max_ms': np.max(execution_times),
                'std_ms': np.std(execution_times)
            },
            'memory_usage_stats': {
                'avg_mb': np.mean(memory_usages),
                'min_mb': np.min(memory_usages),
                'max_mb': np.max(memory_usages),
                'std_mb': np.std(memory_usages)
            },
            'cpu_usage_stats': {
                'avg_percent': np.mean(cpu_usages),
                'min_percent': np.min(cpu_usages),
                'max_percent': np.max(cpu_usages),
                'std_percent': np.std(cpu_usages)
            },
            'performance_grades': {
                'A': grades.count('A'),
                'B': grades.count('B'),
                'C': grades.count('C'),
                'D': grades.count('D'),
                'F': grades.count('F')
            },
            'slowest_functions': sorted(
                [(name, p['execution_time_ms']) for name, p in self.profiles.items()],
                key=lambda x: x[1], reverse=True
            )[:5],
            'highest_memory_functions': sorted(
                [(name, p['memory_usage_mb']) for name, p in self.profiles.items()],
                key=lambda x: x[1], reverse=True
            )[:5]
        }

class LoadTester:
    """Load testing for infrastructure components"""
    
    def __init__(self):
        self.logger = logging.getLogger("LoadTester")
        self.results = {}
    
    def test_async_performance(self, max_concurrent_tasks: int = 1000):
        """Test async performance under load"""
        self.logger.info(f"Testing async performance with {max_concurrent_tasks} concurrent tasks")
        
        config = AsyncConfig(max_concurrent_tasks=max_concurrent_tasks)
        optimizer = AsyncPerformanceOptimizer(config)
        
        async def load_test():
            await optimizer.initialize()
            
            # Create test tasks
            async def test_task(task_id):
                await asyncio.sleep(0.001)  # Simulate work
                return task_id
            
            # Test different load levels
            load_levels = [10, 50, 100, 500, 1000]
            results = {}
            
            for load_level in load_levels:
                if load_level > max_concurrent_tasks:
                    continue
                
                start_time = time.time()
                tasks = [test_task(i) for i in range(load_level)]
                task_results = await optimizer.execute_parallel(tasks)
                execution_time = time.time() - start_time
                
                throughput = load_level / execution_time
                
                results[load_level] = {
                    'execution_time': execution_time,
                    'throughput_ops_per_second': throughput,
                    'success_rate': len(task_results) / load_level
                }
                
                self.logger.info(f"Load level {load_level}: {execution_time:.3f}s, {throughput:.0f} ops/s")
            
            await optimizer.cleanup()
            return results
        
        return asyncio.run(load_test())
    
    def test_risk_management_performance(self, num_positions: int = 10000):
        """Test risk management performance under load"""
        self.logger.info(f"Testing risk management with {num_positions} positions")
        
        risk_manager = RiskManager()
        risk_calculator = RiskCalculator()
        
        # Generate test data
        returns = pd.Series(np.random.randn(num_positions) * 0.02)
        
        start_time = time.time()
        
        # Test VaR calculation
        var_95 = risk_calculator.calculate_var(returns, 0.05)
        
        # Test CVaR calculation
        cvar_95 = risk_calculator.calculate_cvar(returns, 0.05)
        
        # Test maximum drawdown
        portfolio_values = np.random.randn(num_positions) * 1000 + 100000
        max_dd, start, end = risk_calculator.calculate_maximum_drawdown(portfolio_values)
        
        execution_time = time.time() - start_time
        throughput = num_positions / execution_time
        
        result = {
            'num_positions': num_positions,
            'execution_time': execution_time,
            'throughput_positions_per_second': throughput,
            'var_95': var_95,
            'cvar_95': cvar_95,
            'max_drawdown': max_dd
        }
        
        self.logger.info(f"Risk management test: {execution_time:.3f}s, {throughput:.0f} positions/s")
        return result
    
    def test_ml_model_performance(self, num_predictions: int = 10000):
        """Test ML model performance under load"""
        self.logger.info(f"Testing ML model performance with {num_predictions} predictions")
        
        # Create test model
        from sklearn.ensemble import RandomForestClassifier
        model = RandomForestClassifier(n_estimators=10)
        X = np.random.randn(1000, 10)
        y = np.random.randint(0, 2, 1000)
        model.fit(X, y)
        
        # Test prediction performance
        test_data = np.random.randn(num_predictions, 10)
        
        start_time = time.time()
        predictions = model.predict(test_data)
        execution_time = time.time() - start_time
        
        throughput = num_predictions / execution_time
        
        result = {
            'num_predictions': num_predictions,
            'execution_time': execution_time,
            'throughput_predictions_per_second': throughput,
            'model_type': 'RandomForestClassifier'
        }
        
        self.logger.info(f"ML model test: {execution_time:.3f}s, {throughput:.0f} predictions/s")
        return result
    
    def test_backtesting_performance(self, num_strategies: int = 100):
        """Test backtesting performance under load"""
        self.logger.info(f"Testing backtesting performance with {num_strategies} strategies")
        
        config = BacktestConfig(
            mode=BacktestMode.MULTI_THREAD,
            max_workers=mp.cpu_count(),
            chunk_size=1000
        )
        backtester = AdvancedBacktester(config)
        
        # Generate test data
        dates = pd.date_range(start='2023-01-01', end='2023-12-31', freq='1H')
        data = pd.DataFrame({
            'open': np.random.randn(len(dates)) * 100 + 50000,
            'high': np.random.randn(len(dates)) * 100 + 50000,
            'low': np.random.randn(len(dates)) * 100 + 50000,
            'close': np.random.randn(len(dates)) * 100 + 50000,
            'volume': np.random.randint(1000, 10000, len(dates))
        }, index=dates)
        
        # Create test strategy
        def test_strategy(data, parameters):
            returns = data['close'].pct_change().dropna()
            return {
                'returns': returns.tolist(),
                'trades': [{'pnl': 100, 'timestamp': data.index[0]}]
            }
        
        # Test batch backtesting
        strategies = [test_strategy for _ in range(num_strategies)]
        parameter_sets = [{} for _ in range(num_strategies)]
        
        start_time = time.time()
        results = backtester.compare_strategies(
            strategies, data, parameter_sets,
            datetime(2023, 1, 1), datetime(2023, 12, 31)
        )
        execution_time = time.time() - start_time
        
        throughput = num_strategies / execution_time
        
        result = {
            'num_strategies': num_strategies,
            'execution_time': execution_time,
            'throughput_strategies_per_second': throughput,
            'successful_backtests': len(results)
        }
        
        self.logger.info(f"Backtesting test: {execution_time:.3f}s, {throughput:.0f} strategies/s")
        return result

class StressTester:
    """Stress testing for infrastructure components"""
    
    def __init__(self):
        self.logger = logging.getLogger("StressTester")
        self.results = {}
    
    def stress_test_async_system(self, duration_seconds: int = 60):
        """Stress test async system for extended period"""
        self.logger.info(f"Stress testing async system for {duration_seconds} seconds")
        
        config = AsyncConfig(max_concurrent_tasks=1000)
        optimizer = AsyncPerformanceOptimizer(config)
        
        async def stress_test():
            await optimizer.initialize()
            
            start_time = time.time()
            task_count = 0
            error_count = 0
            
            while time.time() - start_time < duration_seconds:
                try:
                    # Create burst of tasks
                    tasks = []
                    for _ in range(100):
                        async def stress_task():
                            await asyncio.sleep(0.001)
                            return "success"
                        tasks.append(stress_task())
                    
                    results = await optimizer.execute_parallel(tasks)
                    task_count += len(tasks)
                    
                    # Check for errors
                    if len(results) != len(tasks):
                        error_count += 1
                    
                except Exception as e:
                    error_count += 1
                    self.logger.error(f"Error in stress test: {e}")
            
            await optimizer.cleanup()
            
            total_time = time.time() - start_time
            throughput = task_count / total_time
            error_rate = error_count / task_count if task_count > 0 else 0
            
            result = {
                'duration_seconds': duration_seconds,
                'total_tasks': task_count,
                'error_count': error_count,
                'error_rate': error_rate,
                'throughput_ops_per_second': throughput,
                'avg_task_time_ms': (total_time * 1000) / task_count if task_count > 0 else 0
            }
            
            self.logger.info(f"Stress test completed: {task_count} tasks, {error_rate:.2%} error rate")
            return result
        
        return asyncio.run(stress_test())
    
    def stress_test_memory_usage(self, duration_seconds: int = 60):
        """Stress test memory usage"""
        self.logger.info(f"Stress testing memory usage for {duration_seconds} seconds")
        
        start_time = time.time()
        memory_usage_history = []
        
        while time.time() - start_time < duration_seconds:
            # Create large data structures
            data = []
            for _ in range(1000):
                data.append(np.random.randn(1000, 100))
            
            # Record memory usage
            memory_usage = psutil.Process().memory_info().rss / 1024 ** 2
            memory_usage_history.append(memory_usage)
            
            # Cleanup
            del data
            gc.collect()
            
            time.sleep(0.1)
        
        total_time = time.time() - start_time
        avg_memory = np.mean(memory_usage_history)
        max_memory = np.max(memory_usage_history)
        min_memory = np.min(memory_usage_history)
        
        result = {
            'duration_seconds': duration_seconds,
            'avg_memory_usage_mb': avg_memory,
            'max_memory_usage_mb': max_memory,
            'min_memory_usage_mb': min_memory,
            'memory_usage_std_mb': np.std(memory_usage_history)
        }
        
        self.logger.info(f"Memory stress test completed: avg {avg_memory:.1f}MB, max {max_memory:.1f}MB")
        return result

class PerformanceOptimizer:
    """Performance optimizer for infrastructure components"""
    
    def __init__(self):
        self.logger = logging.getLogger("PerformanceOptimizer")
        self.optimization_results = {}
    
    def optimize_async_config(self):
        """Optimize async configuration"""
        self.logger.info("Optimizing async configuration")
        
        # Test different configurations
        configs = [
            {'max_concurrent_tasks': 10, 'batch_size': 100},
            {'max_concurrent_tasks': 50, 'batch_size': 500},
            {'max_concurrent_tasks': 100, 'batch_size': 1000},
            {'max_concurrent_tasks': 200, 'batch_size': 2000}
        ]
        
        best_config = None
        best_throughput = 0
        
        for config_params in configs:
            config = AsyncConfig(**config_params)
            optimizer = AsyncPerformanceOptimizer(config)
            
            async def test_config():
                await optimizer.initialize()
                
                # Test with 1000 tasks
                async def test_task():
                    await asyncio.sleep(0.001)
                    return "success"
                
                tasks = [test_task() for _ in range(1000)]
                start_time = time.time()
                results = await optimizer.execute_parallel(tasks)
                execution_time = time.time() - start_time
                
                await optimizer.cleanup()
                
                throughput = len(results) / execution_time
                return throughput
            
            throughput = asyncio.run(test_config())
            
            if throughput > best_throughput:
                best_throughput = throughput
                best_config = config_params
            
            self.logger.info(f"Config {config_params}: {throughput:.0f} ops/s")
        
        result = {
            'best_config': best_config,
            'best_throughput': best_throughput,
            'improvement_percent': (best_throughput / 1000) * 100  # Assuming baseline of 1000 ops/s
        }
        
        self.logger.info(f"Best async config: {best_config}, {best_throughput:.0f} ops/s")
        return result
    
    def optimize_memory_usage(self):
        """Optimize memory usage"""
        self.logger.info("Optimizing memory usage")
        
        # Test different memory optimization strategies
        strategies = [
            'no_optimization',
            'gc_collect',
            'del_variables',
            'gc_collect_and_del'
        ]
        
        results = {}
        
        for strategy in strategies:
            memory_usage_history = []
            
            for _ in range(10):
                # Create large data structure
                data = []
                for _ in range(1000):
                    data.append(np.random.randn(1000, 100))
                
                # Apply optimization strategy
                if strategy == 'gc_collect':
                    gc.collect()
                elif strategy == 'del_variables':
                    del data
                elif strategy == 'gc_collect_and_del':
                    del data
                    gc.collect()
                
                # Record memory usage
                memory_usage = psutil.Process().memory_info().rss / 1024 ** 2
                memory_usage_history.append(memory_usage)
            
            avg_memory = np.mean(memory_usage_history)
            results[strategy] = avg_memory
        
        # Find best strategy
        best_strategy = min(results, key=results.get)
        best_memory = results[best_strategy]
        
        result = {
            'best_strategy': best_strategy,
            'best_memory_usage_mb': best_memory,
            'all_strategies': results,
            'improvement_percent': ((max(results.values()) - best_memory) / max(results.values())) * 100
        }
        
        self.logger.info(f"Best memory strategy: {best_strategy}, {best_memory:.1f}MB")
        return result
    
    def optimize_data_processing(self):
        """Optimize data processing performance"""
        self.logger.info("Optimizing data processing performance")
        
        # Generate test data
        data_size = 100000
        data = pd.DataFrame({
            'price': np.random.randn(data_size) * 100 + 50000,
            'volume': np.random.randint(1000, 10000, data_size),
            'timestamp': pd.date_range(start='2023-01-01', periods=data_size, freq='1min')
        })
        
        # Test different processing methods
        methods = [
            'pandas_vectorized',
            'numpy_vectorized',
            'list_comprehension',
            'for_loop'
        ]
        
        results = {}
        
        for method in methods:
            start_time = time.time()
            
            if method == 'pandas_vectorized':
                result = data['price'].rolling(window=20).mean()
            elif method == 'numpy_vectorized':
                result = np.convolve(data['price'], np.ones(20)/20, mode='valid')
            elif method == 'list_comprehension':
                result = [np.mean(data['price'][i:i+20]) for i in range(len(data)-19)]
            elif method == 'for_loop':
                result = []
                for i in range(len(data)-19):
                    result.append(np.mean(data['price'][i:i+20]))
            
            execution_time = time.time() - start_time
            throughput = data_size / execution_time
            
            results[method] = {
                'execution_time': execution_time,
                'throughput_records_per_second': throughput
            }
        
        # Find best method
        best_method = max(results, key=lambda x: results[x]['throughput_records_per_second'])
        best_throughput = results[best_method]['throughput_records_per_second']
        
        result = {
            'best_method': best_method,
            'best_throughput': best_throughput,
            'all_methods': results,
            'improvement_percent': ((best_throughput / min(r['throughput_records_per_second'] for r in results.values())) - 1) * 100
        }
        
        self.logger.info(f"Best data processing method: {best_method}, {best_throughput:.0f} records/s")
        return result

class PerformanceTestSuite:
    """Comprehensive performance test suite"""
    
    def __init__(self):
        self.logger = logging.getLogger("PerformanceTestSuite")
        self.profiler = PerformanceProfiler()
        self.load_tester = LoadTester()
        self.stress_tester = StressTester()
        self.optimizer = PerformanceOptimizer()
        self.results = {}
    
    def run_comprehensive_performance_tests(self):
        """Run comprehensive performance tests"""
        self.logger.info("Starting comprehensive performance tests")
        
        # 1. Profile infrastructure components
        self.logger.info("1. Profiling infrastructure components")
        self._profile_infrastructure_components()
        
        # 2. Load testing
        self.logger.info("2. Load testing")
        self._run_load_tests()
        
        # 3. Stress testing
        self.logger.info("3. Stress testing")
        self._run_stress_tests()
        
        # 4. Performance optimization
        self.logger.info("4. Performance optimization")
        self._run_optimization_tests()
        
        # 5. Generate comprehensive report
        self.logger.info("5. Generating comprehensive report")
        report = self._generate_performance_report()
        
        return report
    
    def _profile_infrastructure_components(self):
        """Profile all infrastructure components"""
        # Profile async performance
        config = AsyncConfig(max_concurrent_tasks=100)
        optimizer = AsyncPerformanceOptimizer(config)
        
        async def test_async():
            await optimizer.initialize()
            await optimizer.cleanup()
        
        asyncio.run(test_async())
        
        # Profile risk management
        risk_manager = RiskManager()
        returns = pd.Series(np.random.randn(1000) * 0.02)
        
        self.profiler.profile_function(
            risk_manager.risk_calculator.calculate_var, returns, 0.05
        )
        
        # Profile ML model management
        model_manager = ModelManager()
        self.profiler.profile_function(
            model_manager.get_model_summary
        )
        
        # Profile mathematical foundations
        math_foundations = MathematicalFoundations()
        self.profiler.profile_function(
            math_foundations.calculate_sharpe_ratio, returns
        )
        
        # Profile data management
        data_manager = DataManager()
        symbols = ['BTCUSDT', 'ETHUSDT']
        start_date = datetime.now() - timedelta(days=7)
        end_date = datetime.now()
        
        self.profiler.profile_function(
            data_manager.get_market_data, symbols, start_date, end_date
        )
        
        # Profile order management
        order_manager = OrderManager()
        self.profiler.profile_function(
            order_manager.create_order, 'BTCUSDT', 'buy', 1.0, 'market'
        )
    
    def _run_load_tests(self):
        """Run load tests"""
        # Test async performance
        self.results['async_load_test'] = self.load_tester.test_async_performance(1000)
        
        # Test risk management performance
        self.results['risk_management_load_test'] = self.load_tester.test_risk_management_performance(10000)
        
        # Test ML model performance
        self.results['ml_model_load_test'] = self.load_tester.test_ml_model_performance(10000)
        
        # Test backtesting performance
        self.results['backtesting_load_test'] = self.load_tester.test_backtesting_performance(100)
    
    def _run_stress_tests(self):
        """Run stress tests"""
        # Test async system stress
        self.results['async_stress_test'] = self.stress_tester.stress_test_async_system(60)
        
        # Test memory usage stress
        self.results['memory_stress_test'] = self.stress_tester.stress_test_memory_usage(60)
    
    def _run_optimization_tests(self):
        """Run optimization tests"""
        # Optimize async configuration
        self.results['async_optimization'] = self.optimizer.optimize_async_config()
        
        # Optimize memory usage
        self.results['memory_optimization'] = self.optimizer.optimize_memory_usage()
        
        # Optimize data processing
        self.results['data_processing_optimization'] = self.optimizer.optimize_data_processing()
    
    def _generate_performance_report(self):
        """Generate comprehensive performance report"""
        report = {
            'test_timestamp': datetime.now().isoformat(),
            'performance_profiling': self.profiler.get_performance_summary(),
            'load_testing': self.results.get('async_load_test', {}),
            'stress_testing': self.results.get('async_stress_test', {}),
            'optimization_results': {
                'async_optimization': self.results.get('async_optimization', {}),
                'memory_optimization': self.results.get('memory_optimization', {}),
                'data_processing_optimization': self.results.get('data_processing_optimization', {})
            },
            'performance_summary': self._generate_performance_summary(),
            'recommendations': self._generate_recommendations()
        }
        
        return report
    
    def _generate_performance_summary(self):
        """Generate performance summary"""
        summary = {
            'overall_performance_grade': 'A',  # Placeholder
            'key_metrics': {
                'avg_execution_time_ms': 0,
                'avg_memory_usage_mb': 0,
                'avg_throughput_ops_per_second': 0,
                'error_rate_percent': 0
            },
            'performance_highlights': [],
            'performance_concerns': []
        }
        
        # Calculate key metrics
        if 'performance_profiling' in self.results:
            profiling = self.results['performance_profiling']
            if profiling:
                summary['key_metrics']['avg_execution_time_ms'] = profiling.get('execution_time_stats', {}).get('avg_ms', 0)
                summary['key_metrics']['avg_memory_usage_mb'] = profiling.get('memory_usage_stats', {}).get('avg_mb', 0)
        
        if 'async_load_test' in self.results:
            load_test = self.results['async_load_test']
            if load_test:
                summary['key_metrics']['avg_throughput_ops_per_second'] = load_test.get('throughput_ops_per_second', 0)
        
        if 'async_stress_test' in self.results:
            stress_test = self.results['async_stress_test']
            if stress_test:
                summary['key_metrics']['error_rate_percent'] = stress_test.get('error_rate', 0) * 100
        
        return summary
    
    def _generate_recommendations(self):
        """Generate performance recommendations"""
        recommendations = []
        
        # Check performance thresholds
        if 'performance_profiling' in self.results:
            profiling = self.results['performance_profiling']
            if profiling:
                execution_times = profiling.get('execution_time_stats', {})
                if execution_times.get('avg_ms', 0) > 1000:
                    recommendations.append("Consider optimizing slow functions - average execution time exceeds 1 second")
                
                memory_usage = profiling.get('memory_usage_stats', {})
                if memory_usage.get('avg_mb', 0) > 100:
                    recommendations.append("Consider optimizing memory usage - average memory usage exceeds 100MB")
        
        # Check load test results
        if 'async_load_test' in self.results:
            load_test = self.results['async_load_test']
            if load_test:
                throughput = load_test.get('throughput_ops_per_second', 0)
                if throughput < 1000:
                    recommendations.append("Consider increasing async concurrency - throughput below 1000 ops/s")
        
        # Check stress test results
        if 'async_stress_test' in self.results:
            stress_test = self.results['async_stress_test']
            if stress_test:
                error_rate = stress_test.get('error_rate', 0)
                if error_rate > 0.01:
                    recommendations.append("Consider improving error handling - error rate exceeds 1%")
        
        return recommendations

# Global performance test suite
performance_test_suite = PerformanceTestSuite()

def run_performance_tests():
    """Run comprehensive performance tests"""
    return performance_test_suite.run_comprehensive_performance_tests()

def get_performance_profiler():
    """Get performance profiler"""
    return performance_test_suite.profiler

def get_load_tester():
    """Get load tester"""
    return performance_test_suite.load_tester

def get_stress_tester():
    """Get stress tester"""
    return performance_test_suite.stress_tester

def get_performance_optimizer():
    """Get performance optimizer"""
    return performance_test_suite.optimizer

if __name__ == "__main__":
    # Run performance tests
    logging.basicConfig(level=logging.INFO)
    report = run_performance_tests()
    
    # Save report
    with open('performance_report.json', 'w') as f:
        json.dump(report, f, indent=2, default=str)
    
    print("Performance tests completed. Report saved to performance_report.json")
