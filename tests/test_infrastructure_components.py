# Comprehensive Testing for New Infrastructure Components
# Production-ready tests for all new infrastructure components

import pytest
import unittest
import asyncio
import time
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Any
import tempfile
import os
from pathlib import Path

# Import infrastructure components
from src.infrastructure.async_performance import AsyncPerformanceOptimizer, AsyncTradingEngine, AsyncConfig
from src.infrastructure.advanced_risk_management import RiskManager, RiskCalculator, RiskMonitor
from src.infrastructure.ml_model_management import ModelManager, ModelVersionManager, ModelPerformanceMonitor
from src.infrastructure.logging_system import LoggingSystem
from src.infrastructure.mathematical_foundations import MathematicalFoundations
from src.infrastructure.data_management import DataManager
from src.infrastructure.order_management import OrderManager
from src.backtesting.advanced_backtesting_optimizations import AdvancedBacktester, BacktestConfig
from src.testing.comprehensive_testing_framework import TestManager, TestRunner, TestSuite

class TestAsyncPerformance:
    """Test async performance optimization"""
    
    def setup_method(self):
        """Setup test method"""
        self.config = AsyncConfig(
            max_concurrent_tasks=10,
            timeout_seconds=5.0,
            retry_attempts=2,
            batch_size=100,
            pipeline_depth=5
        )
        self.optimizer = AsyncPerformanceOptimizer(self.config)
        self.trading_engine = AsyncTradingEngine(self.optimizer)
    
    @pytest.mark.asyncio
    async def test_async_optimizer_initialization(self):
        """Test async optimizer initialization"""
        await self.optimizer.initialize()
        assert self.optimizer.session_pool is not None
        await self.optimizer.cleanup()
    
    @pytest.mark.asyncio
    async def test_parallel_execution(self):
        """Test parallel task execution"""
        await self.optimizer.initialize()
        
        # Create test tasks
        async def test_task(delay):
            await asyncio.sleep(delay)
            return delay
        
        tasks = [test_task(0.1) for _ in range(5)]
        results = await self.optimizer.execute_parallel(tasks)
        
        assert len(results) == 5
        assert all(result == 0.1 for result in results)
        
        await self.optimizer.cleanup()
    
    @pytest.mark.asyncio
    async def test_retry_mechanism(self):
        """Test retry mechanism"""
        await self.optimizer.initialize()
        
        call_count = 0
        
        async def failing_task():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("Test error")
            return "success"
        
        result = await self.optimizer.execute_with_retry(failing_task())
        
        assert result == "success"
        assert call_count == 3
        
        await self.optimizer.cleanup()
    
    @pytest.mark.asyncio
    async def test_trading_engine_parallel_orders(self):
        """Test trading engine parallel order execution"""
        await self.optimizer.initialize()
        
        # Create test orders
        orders = [
            {'order_id': f'order_{i}', 'symbol': 'BTCUSDT', 'side': 'buy', 'quantity': 1}
            for i in range(5)
        ]
        
        results = await self.trading_engine.execute_orders_parallel(orders)
        
        assert len(results) == 5
        assert all(result['status'] == 'filled' for result in results)
        
        await self.optimizer.cleanup()
    
    def test_performance_metrics(self):
        """Test performance metrics collection"""
        metrics = self.optimizer.get_performance_metrics()
        
        assert 'tasks_completed' in metrics
        assert 'tasks_failed' in metrics
        assert 'avg_execution_time' in metrics
        assert 'concurrent_tasks' in metrics

class TestAdvancedRiskManagement:
    """Test advanced risk management"""
    
    def setup_method(self):
        """Setup test method"""
        self.risk_manager = RiskManager()
        self.risk_calculator = RiskCalculator()
        self.risk_monitor = RiskMonitor()
    
    def test_risk_calculator_var(self):
        """Test VaR calculation"""
        returns = pd.Series([0.01, -0.02, 0.03, -0.01, 0.02, -0.03, 0.01, -0.02])
        var_95 = self.risk_calculator.calculate_var(returns, 0.05)
        
        assert isinstance(var_95, float)
        assert var_95 <= 0  # VaR should be negative for losses
    
    def test_risk_calculator_cvar(self):
        """Test CVaR calculation"""
        returns = pd.Series([0.01, -0.02, 0.03, -0.01, 0.02, -0.03, 0.01, -0.02])
        cvar_95 = self.risk_calculator.calculate_cvar(returns, 0.05)
        
        assert isinstance(cvar_95, float)
        assert cvar_95 <= 0  # CVaR should be negative for losses
    
    def test_risk_calculator_max_drawdown(self):
        """Test maximum drawdown calculation"""
        portfolio_values = [100, 105, 103, 108, 102, 110, 107, 115]
        max_dd, start, end = self.risk_calculator.calculate_maximum_drawdown(portfolio_values)
        
        assert isinstance(max_dd, float)
        assert 0 <= max_dd <= 1  # Drawdown should be between 0 and 1
        assert isinstance(start, int)
        assert isinstance(end, int)
    
    def test_risk_calculator_concentration_risk(self):
        """Test concentration risk calculation"""
        from src.infrastructure.advanced_risk_management import Position
        
        positions = [
            Position('BTC', 1000, 50000, 50000000, 0, 0, datetime.now()),
            Position('ETH', 500, 3000, 1500000, 0, 0, datetime.now()),
            Position('ADA', 10000, 1, 10000, 0, 0, datetime.now())
        ]
        
        concentration_risk = self.risk_calculator.calculate_concentration_risk(positions)
        
        assert 'hhi' in concentration_risk
        assert 'max_position_weight' in concentration_risk
        assert 'concentration_risk_score' in concentration_risk
    
    def test_risk_monitor_position_update(self):
        """Test risk monitor position update"""
        from src.infrastructure.advanced_risk_management import Position
        
        position = Position('BTC', 1000, 50000, 50000000, 0, 0, datetime.now())
        self.risk_monitor.update_position(position)
        
        assert 'BTC' in self.risk_monitor.positions
        assert self.risk_monitor.positions['BTC'].symbol == 'BTC'
    
    def test_risk_monitor_portfolio_risk(self):
        """Test portfolio risk calculation"""
        from src.infrastructure.advanced_risk_management import Position
        
        # Add test positions
        positions = [
            Position('BTC', 1000, 50000, 50000000, 0, 0, datetime.now()),
            Position('ETH', 500, 3000, 1500000, 0, 0, datetime.now())
        ]
        
        for pos in positions:
            self.risk_monitor.update_position(pos)
        
        # Update portfolio value
        self.risk_monitor.update_portfolio_value(51500000)
        
        portfolio_risk = self.risk_monitor.calculate_portfolio_risk()
        
        assert 'total_risk' in portfolio_risk
        assert 'portfolio_value' in portfolio_risk
        assert 'position_count' in portfolio_risk
    
    def test_risk_manager_trade_check(self):
        """Test risk manager trade check"""
        is_allowed, message = self.risk_manager.check_trade_risk('BTC', 100, 50000)
        
        assert isinstance(is_allowed, bool)
        assert isinstance(message, str)
    
    def test_risk_manager_report(self):
        """Test risk manager report generation"""
        report = self.risk_manager.get_risk_report()
        
        assert 'risk_summary' in report
        assert 'risk_limits' in report
        assert 'positions' in report

class TestMLModelManagement:
    """Test ML model management"""
    
    def setup_method(self):
        """Setup test method"""
        self.temp_dir = tempfile.mkdtemp()
        self.model_manager = ModelManager(self.temp_dir)
    
    def teardown_method(self):
        """Teardown test method"""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_model_registration(self):
        """Test model registration"""
        from sklearn.ensemble import RandomForestClassifier
        from src.infrastructure.ml_model_management import ModelMetadata, ModelType, ModelFramework
        
        # Create test model
        model = RandomForestClassifier(n_estimators=10)
        X = np.random.randn(100, 5)
        y = np.random.randint(0, 2, 100)
        model.fit(X, y)
        
        # Create metadata
        metadata = ModelMetadata(
            model_id="test_model_1",
            name="test_model",
            version="1.0",
            model_type=ModelType.CLASSIFICATION,
            framework=ModelFramework.SKLEARN,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status=ModelStatus.TRAINED
        )
        
        # Register model
        model_id = self.model_manager.version_manager.register_model(model, metadata)
        
        assert model_id == "test_model_1"
        assert "test_model" in self.model_manager.version_manager.models
    
    def test_model_loading(self):
        """Test model loading"""
        from sklearn.ensemble import RandomForestClassifier
        from src.infrastructure.ml_model_management import ModelMetadata, ModelType, ModelFramework
        
        # Create and register test model
        model = RandomForestClassifier(n_estimators=10)
        X = np.random.randn(100, 5)
        y = np.random.randint(0, 2, 100)
        model.fit(X, y)
        
        metadata = ModelMetadata(
            model_id="test_model_2",
            name="test_model_2",
            version="1.0",
            model_type=ModelType.CLASSIFICATION,
            framework=ModelFramework.SKLEARN,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status=ModelStatus.TRAINED
        )
        
        self.model_manager.version_manager.register_model(model, metadata)
        
        # Load model
        loaded_model, loaded_metadata = self.model_manager.version_manager.load_model("test_model_2", "1.0")
        
        assert loaded_model is not None
        assert loaded_metadata.model_id == "test_model_2"
    
    def test_model_deployment(self):
        """Test model deployment"""
        from sklearn.ensemble import RandomForestClassifier
        from src.infrastructure.ml_model_management import ModelMetadata, ModelType, ModelFramework
        
        # Create and register test model
        model = RandomForestClassifier(n_estimators=10)
        X = np.random.randn(100, 5)
        y = np.random.randint(0, 2, 100)
        model.fit(X, y)
        
        metadata = ModelMetadata(
            model_id="test_model_3",
            name="test_model_3",
            version="1.0",
            model_type=ModelType.CLASSIFICATION,
            framework=ModelFramework.SKLEARN,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status=ModelStatus.TRAINED
        )
        
        self.model_manager.version_manager.register_model(model, metadata)
        
        # Deploy model
        success = self.model_manager.version_manager.deploy_model("test_model_3", "1.0")
        
        assert success
        assert "test_model_3" in self.model_manager.version_manager.current_versions
    
    def test_model_prediction(self):
        """Test model prediction"""
        from sklearn.ensemble import RandomForestClassifier
        from src.infrastructure.ml_model_management import ModelMetadata, ModelType, ModelFramework
        
        # Create and register test model
        model = RandomForestClassifier(n_estimators=10)
        X = np.random.randn(100, 5)
        y = np.random.randint(0, 2, 100)
        model.fit(X, y)
        
        metadata = ModelMetadata(
            model_id="test_model_4",
            name="test_model_4",
            version="1.0",
            model_type=ModelType.CLASSIFICATION,
            framework=ModelFramework.SKLEARN,
            created_at=datetime.now(),
            updated_at=datetime.now(),
            status=ModelStatus.DEPLOYED
        )
        
        self.model_manager.version_manager.register_model(model, metadata)
        self.model_manager.version_manager.deploy_model("test_model_4", "1.0")
        
        # Make prediction
        test_data = np.random.randn(1, 5)
        prediction = self.model_manager.predict("test_model_4", test_data)
        
        assert prediction is not None
        assert len(prediction) == 1
    
    def test_performance_monitoring(self):
        """Test performance monitoring"""
        from src.infrastructure.ml_model_management import ModelPerformance
        
        # Record performance
        performance = ModelPerformance(
            model_id="test_model",
            metric_name="accuracy",
            metric_value=0.85,
            metric_type="accuracy",
            dataset_split="test",
            timestamp=datetime.now()
        )
        
        self.model_manager.performance_monitor.record_performance(performance)
        
        # Get performance summary
        summary = self.model_manager.performance_monitor.get_performance_summary("test_model")
        
        assert 'total_evaluations' in summary
        assert summary['total_evaluations'] == 1

class TestAdvancedBacktesting:
    """Test advanced backtesting optimizations"""
    
    def setup_method(self):
        """Setup test method"""
        self.config = BacktestConfig(
            mode=BacktestMode.MULTI_THREAD,
            max_workers=2,
            chunk_size=100,
            memory_limit_gb=1.0
        )
        self.backtester = AdvancedBacktester(self.config)
    
    def test_backtest_execution(self):
        """Test backtest execution"""
        # Create test data
        dates = pd.date_range(start='2023-01-01', end='2023-01-31', freq='1H')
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
        
        # Run backtest
        result = self.backtester.run_backtest(
            test_strategy, data, {}, 
            datetime(2023, 1, 1), datetime(2023, 1, 31)
        )
        
        assert result.strategy_name == 'test_strategy'
        assert result.execution_time > 0
        assert result.memory_usage_mb >= 0
    
    def test_parameter_optimization(self):
        """Test parameter optimization"""
        # Create test data
        dates = pd.date_range(start='2023-01-01', end='2023-01-31', freq='1H')
        data = pd.DataFrame({
            'close': np.random.randn(len(dates)) * 100 + 50000
        }, index=dates)
        
        # Create test strategy
        def test_strategy(data, parameters):
            lookback = parameters.get('lookback', 10)
            returns = data['close'].pct_change(lookback).dropna()
            return {
                'returns': returns.tolist(),
                'trades': [{'pnl': 100, 'timestamp': data.index[0]}]
            }
        
        # Define parameter space
        parameter_space = {
            'lookback': [5, 10, 15, 20]
        }
        
        # Run optimization
        result = self.backtester.run_optimization(
            test_strategy, data, parameter_space,
            datetime(2023, 1, 1), datetime(2023, 1, 31)
        )
        
        assert 'best_parameters' in result
        assert 'best_result' in result
        assert 'lookback' in result['best_parameters']
    
    def test_strategy_comparison(self):
        """Test strategy comparison"""
        # Create test data
        dates = pd.date_range(start='2023-01-01', end='2023-01-31', freq='1H')
        data = pd.DataFrame({
            'close': np.random.randn(len(dates)) * 100 + 50000
        }, index=dates)
        
        # Create test strategies
        def strategy1(data, parameters):
            returns = data['close'].pct_change().dropna()
            return {
                'returns': returns.tolist(),
                'trades': [{'pnl': 100, 'timestamp': data.index[0]}]
            }
        
        def strategy2(data, parameters):
            returns = data['close'].pct_change(2).dropna()
            return {
                'returns': returns.tolist(),
                'trades': [{'pnl': 150, 'timestamp': data.index[0]}]
            }
        
        strategies = [strategy1, strategy2]
        parameter_sets = [{}, {}]
        
        # Run comparison
        results = self.backtester.compare_strategies(
            strategies, data, parameter_sets,
            datetime(2023, 1, 1), datetime(2023, 1, 31)
        )
        
        assert len(results) == 2
        assert all(hasattr(result, 'sharpe_ratio') for result in results)
    
    def test_summary_report(self):
        """Test summary report generation"""
        # Run a test backtest first
        dates = pd.date_range(start='2023-01-01', end='2023-01-31', freq='1H')
        data = pd.DataFrame({
            'close': np.random.randn(len(dates)) * 100 + 50000
        }, index=dates)
        
        def test_strategy(data, parameters):
            returns = data['close'].pct_change().dropna()
            return {
                'returns': returns.tolist(),
                'trades': [{'pnl': 100, 'timestamp': data.index[0]}]
            }
        
        self.backtester.run_backtest(
            test_strategy, data, {}, 
            datetime(2023, 1, 1), datetime(2023, 1, 31)
        )
        
        # Generate report
        report = self.backtester.get_summary_report()
        
        assert 'total_backtests' in report
        assert 'performance_summary' in report
        assert 'execution_stats' in report

class TestComprehensiveTestingFramework:
    """Test comprehensive testing framework"""
    
    def setup_method(self):
        """Setup test method"""
        self.test_manager = TestManager()
        self.test_runner = TestRunner(max_workers=2)
    
    def test_test_suite_creation(self):
        """Test test suite creation"""
        from src.testing.comprehensive_testing_framework import TestSuite, TestPriority
        
        suite = TestSuite(
            suite_id="test_suite_1",
            name="Test Suite 1",
            description="Test suite for testing",
            test_files=["test_file.py"],
            test_functions=["test_function"],
            priority=TestPriority.HIGH
        )
        
        self.test_manager.add_test_suite(suite)
        
        assert "test_suite_1" in self.test_manager.test_suites
        assert self.test_manager.test_suites["test_suite_1"].name == "Test Suite 1"
    
    def test_test_execution(self):
        """Test test execution"""
        from src.testing.comprehensive_testing_framework import TestSuite, TestPriority
        
        suite = TestSuite(
            suite_id="test_suite_2",
            name="Test Suite 2",
            description="Test suite for execution testing",
            test_files=["test_file.py"],
            test_functions=["test_function_1", "test_function_2"],
            priority=TestPriority.MEDIUM
        )
        
        results = self.test_runner.run_test_suite(suite)
        
        assert len(results) == 2
        assert all(hasattr(result, 'test_name') for result in results)
    
    def test_performance_testing(self):
        """Test performance testing"""
        from src.testing.comprehensive_testing_framework import TestSuite, TestPriority
        
        suite = TestSuite(
            suite_id="performance_tests",
            name="Performance Tests",
            description="Performance testing suite",
            test_files=["test_performance.py"],
            test_functions=["test_performance"],
            priority=TestPriority.MEDIUM
        )
        
        performance_results = self.test_runner.run_performance_tests(suite)
        
        assert 'data_processing' in performance_results
        assert 'memory_usage' in performance_results
    
    def test_load_testing(self):
        """Test load testing"""
        from src.testing.comprehensive_testing_framework import TestSuite, TestPriority
        
        suite = TestSuite(
            suite_id="load_tests",
            name="Load Tests",
            description="Load testing suite",
            test_files=["test_load.py"],
            test_functions=["test_load"],
            priority=TestPriority.MEDIUM
        )
        
        load_results = self.test_runner.run_load_tests(suite)
        
        assert 'concurrent_execution' in load_results
    
    def test_test_report_generation(self):
        """Test test report generation"""
        # Run some tests first
        from src.testing.comprehensive_testing_framework import TestSuite, TestPriority
        
        suite = TestSuite(
            suite_id="report_tests",
            name="Report Tests",
            description="Test suite for report generation",
            test_files=["test_report.py"],
            test_functions=["test_report"],
            priority=TestPriority.LOW
        )
        
        self.test_runner.run_test_suite(suite)
        
        # Generate report
        report = self.test_runner.generate_test_report()
        
        assert 'test_summary' in report
        assert 'performance_summary' in report
        assert 'coverage_summary' in report

class TestInfrastructureIntegration:
    """Test infrastructure integration"""
    
    def setup_method(self):
        """Setup test method"""
        self.logging_system = LoggingSystem()
        self.math_foundations = MathematicalFoundations()
        self.data_manager = DataManager()
        self.order_manager = OrderManager()
    
    def test_logging_system(self):
        """Test logging system"""
        logger = self.logging_system.get_logger("test_logger")
        
        assert logger is not None
        assert logger.name == "test_logger"
    
    def test_mathematical_foundations(self):
        """Test mathematical foundations"""
        # Test basic calculations
        returns = pd.Series([0.01, -0.02, 0.03, -0.01, 0.02])
        
        sharpe_ratio = self.math_foundations.calculate_sharpe_ratio(returns)
        assert isinstance(sharpe_ratio, float)
        
        max_drawdown = self.math_foundations.calculate_maximum_drawdown([100, 105, 103, 108, 102])
        assert isinstance(max_drawdown, float)
        assert 0 <= max_drawdown <= 1
    
    def test_data_manager(self):
        """Test data manager"""
        # Test data generation
        symbols = ['BTCUSDT', 'ETHUSDT']
        start_date = datetime.now() - timedelta(days=7)
        end_date = datetime.now()
        
        data = self.data_manager.get_market_data(symbols, start_date, end_date)
        
        # Should return None for demo data
        assert data is None or isinstance(data, dict)
    
    def test_order_manager(self):
        """Test order manager"""
        # Test order creation
        order = self.order_manager.create_order(
            symbol='BTCUSDT',
            side='buy',
            quantity=1.0,
            order_type='market'
        )
        
        assert order is not None
        assert order.symbol == 'BTCUSDT'
        assert order.side == 'buy'
        assert order.quantity == 1.0

# Integration tests
class TestIntegration:
    """Integration tests for infrastructure components"""
    
    def test_full_system_integration(self):
        """Test full system integration"""
        # Initialize all components
        logging_system = LoggingSystem()
        math_foundations = MathematicalFoundations()
        data_manager = DataManager()
        order_manager = OrderManager()
        
        # Test integration
        logger = logging_system.get_logger("integration_test")
        logger.info("Testing system integration")
        
        # Test mathematical calculations
        returns = pd.Series([0.01, -0.02, 0.03, -0.01, 0.02])
        sharpe_ratio = math_foundations.calculate_sharpe_ratio(returns)
        
        assert isinstance(sharpe_ratio, float)
        
        # Test order management
        order = order_manager.create_order('BTCUSDT', 'buy', 1.0, 'market')
        assert order.symbol == 'BTCUSDT'
    
    @pytest.mark.asyncio
    async def test_async_integration(self):
        """Test async integration"""
        from src.infrastructure.async_performance import AsyncConfig, AsyncPerformanceOptimizer
        
        config = AsyncConfig(max_concurrent_tasks=5)
        optimizer = AsyncPerformanceOptimizer(config)
        
        await optimizer.initialize()
        
        # Test async execution
        async def test_task():
            await asyncio.sleep(0.01)
            return "success"
        
        tasks = [test_task() for _ in range(3)]
        results = await optimizer.execute_parallel(tasks)
        
        assert len(results) == 3
        assert all(result == "success" for result in results)
        
        await optimizer.cleanup()

# Performance tests
class TestPerformance:
    """Performance tests for infrastructure components"""
    
    def test_async_performance(self):
        """Test async performance"""
        from src.infrastructure.async_performance import AsyncConfig, AsyncPerformanceOptimizer
        
        config = AsyncConfig(max_concurrent_tasks=10)
        optimizer = AsyncPerformanceOptimizer(config)
        
        start_time = time.time()
        
        # Test parallel execution performance
        async def performance_test():
            await optimizer.initialize()
            
            async def test_task(delay):
                await asyncio.sleep(delay)
                return delay
            
            tasks = [test_task(0.001) for _ in range(100)]
            results = await optimizer.execute_parallel(tasks)
            
            await optimizer.cleanup()
            return len(results)
        
        result = asyncio.run(performance_test())
        execution_time = time.time() - start_time
        
        assert result == 100
        assert execution_time < 5.0  # Should complete within 5 seconds
    
    def test_risk_management_performance(self):
        """Test risk management performance"""
        from src.infrastructure.advanced_risk_management import RiskCalculator
        
        calculator = RiskCalculator()
        
        # Test with large dataset
        returns = pd.Series(np.random.randn(10000) * 0.02)
        
        start_time = time.time()
        
        var_95 = calculator.calculate_var(returns, 0.05)
        cvar_95 = calculator.calculate_cvar(returns, 0.05)
        
        execution_time = time.time() - start_time
        
        assert isinstance(var_95, float)
        assert isinstance(cvar_95, float)
        assert execution_time < 1.0  # Should complete within 1 second

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
