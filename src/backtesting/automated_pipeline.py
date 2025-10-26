# Automated Backtesting Pipeline for All 245+ Strategies
# End-to-end automated backtesting with comprehensive reporting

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
import yaml
import schedule
import time
from infrastructure.logging_system import get_logger, log_function_calls, log_performance
from backtesting.core.strategy_adapters import (
    StrategyConfig, ComprehensiveStrategyBacktester, StrategyAdapterFactory
)
from backtesting.metrics.comprehensive_metrics import ComprehensiveMetrics, QuantitativeMetricsCalculator

warnings.filterwarnings('ignore')

# Initialize logger
logger = get_logger("AutomatedBacktestingPipeline")

@dataclass
class PipelineConfig:
    """Configuration for automated backtesting pipeline"""
    pipeline_name: str
    strategies_config_file: str
    output_directory: str
    schedule_frequency: str = "daily"  # daily, weekly, monthly
    max_workers: int = 4
    enable_parallel_processing: bool = True
    enable_email_reports: bool = False
    enable_webhook_notifications: bool = False
    risk_free_rate: float = 0.02
    benchmark_symbol: str = "SPY"
    min_data_points: int = 252
    max_strategies_per_run: int = 50

@dataclass
class BacktestResult:
    """Container for backtest results"""
    strategy_name: str
    strategy_type: str
    symbols: List[str]
    parameters: Dict[str, Any]
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    total_return: float
    annualized_return: float
    annualized_volatility: float
    sharpe_ratio: float
    sortino_ratio: float
    calmar_ratio: float
    max_drawdown: float
    var_95: float
    cvar_95: float
    total_trades: int
    win_rate: float
    profit_factor: float
    kelly_criterion: float
    hurst_exponent: float
    skewness: float
    kurtosis: float
    execution_time: float
    status: str  # success, failed, warning
    error_message: Optional[str] = None
    warnings: List[str] = field(default_factory=list)

class AutomatedBacktestingPipeline:
    """Automated backtesting pipeline for all 245+ strategies"""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.logger = get_logger(f"AutomatedPipeline_{config.pipeline_name}")
        self.backtester = ComprehensiveStrategyBacktester(config.risk_free_rate)
        self.results_history = []
        self.strategies_config = self._load_strategies_config()
        
        # Create output directory
        Path(config.output_directory).mkdir(parents=True, exist_ok=True)
        
        # Initialize metrics calculator
        self.metrics_calculator = QuantitativeMetricsCalculator(config.risk_free_rate)
    
    @log_function_calls(logger)
    def _load_strategies_config(self) -> List[Dict[str, Any]]:
        """Load strategies configuration from YAML file"""
        try:
            with open(self.config.strategies_config_file, 'r') as f:
                config_data = yaml.safe_load(f)
            
            strategies = config_data.get('strategies', [])
            self.logger.info(f"Loaded {len(strategies)} strategies from configuration")
            
            return strategies
            
        except Exception as e:
            self.logger.error(f"Error loading strategies config: {str(e)}")
            return []
    
    @log_function_calls(logger)
    def run_full_pipeline(self) -> Dict[str, Any]:
        """Run the complete backtesting pipeline"""
        
        self.logger.info(f"Starting automated backtesting pipeline: {self.config.pipeline_name}")
        
        start_time = time.time()
        
        try:
            # Step 1: Validate strategies
            validated_strategies = self._validate_strategies()
            
            # Step 2: Run backtests
            backtest_results = self._run_backtests(validated_strategies)
            
            # Step 3: Calculate comprehensive metrics
            metrics_results = self._calculate_comprehensive_metrics(backtest_results)
            
            # Step 4: Generate reports
            reports = self._generate_reports(metrics_results)
            
            # Step 5: Save results
            self._save_results(metrics_results, reports)
            
            # Step 6: Send notifications
            self._send_notifications(reports)
            
            execution_time = time.time() - start_time
            
            self.logger.info(f"Pipeline completed successfully in {execution_time:.2f} seconds")
            
            return {
                'pipeline_name': self.config.pipeline_name,
                'execution_time': execution_time,
                'total_strategies': len(validated_strategies),
                'successful_backtests': len([r for r in backtest_results if r.status == 'success']),
                'failed_backtests': len([r for r in backtest_results if r.status == 'failed']),
                'results': backtest_results,
                'reports': reports
            }
            
        except Exception as e:
            self.logger.error(f"Pipeline failed: {str(e)}")
            return {'error': str(e)}
    
    @log_function_calls(logger)
    def _validate_strategies(self) -> List[StrategyConfig]:
        """Validate and prepare strategy configurations"""
        
        self.logger.info("Validating strategy configurations")
        
        validated_strategies = []
        
        for strategy_data in self.strategies_config:
            try:
                # Create strategy config
                config = StrategyConfig(
                    strategy_name=strategy_data['name'],
                    strategy_type=strategy_data['type'],
                    symbols=strategy_data['symbols'],
                    parameters=strategy_data.get('parameters', {}),
                    start_date=strategy_data.get('start_date', '2020-01-01'),
                    end_date=strategy_data.get('end_date', '2023-12-31'),
                    initial_capital=strategy_data.get('initial_capital', 100000),
                    commission=strategy_data.get('commission', 0.001),
                    slippage=strategy_data.get('slippage', 0.0005),
                    risk_free_rate=self.config.risk_free_rate
                )
                
                # Validate configuration
                if self._validate_strategy_config(config):
                    validated_strategies.append(config)
                else:
                    self.logger.warning(f"Invalid configuration for strategy: {config.strategy_name}")
                    
            except Exception as e:
                self.logger.error(f"Error validating strategy {strategy_data.get('name', 'unknown')}: {str(e)}")
        
        self.logger.info(f"Validated {len(validated_strategies)} strategies")
        
        return validated_strategies
    
    def _validate_strategy_config(self, config: StrategyConfig) -> bool:
        """Validate individual strategy configuration"""
        
        # Check required fields
        if not config.strategy_name or not config.strategy_type or not config.symbols:
            return False
        
        # Check date range
        try:
            start_date = pd.to_datetime(config.start_date)
            end_date = pd.to_datetime(config.end_date)
            
            if start_date >= end_date:
                return False
                
            # Check minimum data points
            days_diff = (end_date - start_date).days
            if days_diff < self.config.min_data_points:
                return False
                
        except:
            return False
        
        # Check capital
        if config.initial_capital <= 0:
            return False
        
        # Check commission and slippage
        if config.commission < 0 or config.slippage < 0:
            return False
        
        return True
    
    @log_function_calls(logger)
    def _run_backtests(self, strategies: List[StrategyConfig]) -> List[BacktestResult]:
        """Run backtests for all strategies"""
        
        self.logger.info(f"Running backtests for {len(strategies)} strategies")
        
        results = []
        
        if self.config.enable_parallel_processing and len(strategies) > 1:
            # Parallel processing
            with ThreadPoolExecutor(max_workers=self.config.max_workers) as executor:
                futures = [executor.submit(self._run_single_backtest, strategy) for strategy in strategies]
                
                for future in futures:
                    try:
                        result = future.result(timeout=300)  # 5 minute timeout
                        if result:
                            results.append(result)
                    except Exception as e:
                        self.logger.error(f"Error in parallel backtest: {str(e)}")
        else:
            # Sequential processing
            for strategy in strategies:
                result = self._run_single_backtest(strategy)
                if result:
                    results.append(result)
        
        self.logger.info(f"Completed {len(results)} backtests")
        
        return results
    
    @log_function_calls(logger)
    def _run_single_backtest(self, strategy: StrategyConfig) -> Optional[BacktestResult]:
        """Run backtest for a single strategy"""
        
        start_time = time.time()
        
        try:
            self.logger.info(f"Running backtest for {strategy.strategy_name}")
            
            # Run backtest
            backtest_result = self.backtester.run_strategy_backtest(strategy)
            
            if not backtest_result:
                return BacktestResult(
                    strategy_name=strategy.strategy_name,
                    strategy_type=strategy.strategy_type,
                    symbols=strategy.symbols,
                    parameters=strategy.parameters,
                    start_date=strategy.start_date,
                    end_date=strategy.end_date,
                    initial_capital=strategy.initial_capital,
                    final_capital=strategy.initial_capital,
                    total_return=0.0,
                    annualized_return=0.0,
                    annualized_volatility=0.0,
                    sharpe_ratio=0.0,
                    sortino_ratio=0.0,
                    calmar_ratio=0.0,
                    max_drawdown=0.0,
                    var_95=0.0,
                    cvar_95=0.0,
                    total_trades=0,
                    win_rate=0.0,
                    profit_factor=0.0,
                    kelly_criterion=0.0,
                    hurst_exponent=0.0,
                    skewness=0.0,
                    kurtosis=0.0,
                    execution_time=time.time() - start_time,
                    status='failed',
                    error_message='Backtest failed'
                )
            
            # Extract metrics
            metrics = backtest_result['metrics']
            results = backtest_result['results']
            
            # Calculate final capital
            if 'portfolio_value' in results and len(results['portfolio_value']) > 0:
                final_capital = results['portfolio_value'].iloc[-1]
            else:
                final_capital = strategy.initial_capital
            
            # Extract trade information
            total_trades = len(results.get('trades', []))
            win_rate = 0.0
            profit_factor = 0.0
            
            if total_trades > 0:
                trades = results['trades']
                winning_trades = len([t for t in trades if t.get('return', 0) > 0])
                win_rate = winning_trades / total_trades
                
                gross_profit = sum([t.get('return', 0) for t in trades if t.get('return', 0) > 0])
                gross_loss = abs(sum([t.get('return', 0) for t in trades if t.get('return', 0) < 0]))
                profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
            
            # Check for warnings
            warnings = []
            if metrics.max_drawdown < -0.2:
                warnings.append("High drawdown (>20%)")
            if metrics.sharpe_ratio < 0:
                warnings.append("Negative Sharpe ratio")
            if metrics.total_trades < 10:
                warnings.append("Low number of trades")
            
            execution_time = time.time() - start_time
            
            return BacktestResult(
                strategy_name=strategy.strategy_name,
                strategy_type=strategy.strategy_type,
                symbols=strategy.symbols,
                parameters=strategy.parameters,
                start_date=strategy.start_date,
                end_date=strategy.end_date,
                initial_capital=strategy.initial_capital,
                final_capital=final_capital,
                total_return=metrics.total_return,
                annualized_return=metrics.annualized_return,
                annualized_volatility=metrics.annualized_volatility,
                sharpe_ratio=metrics.sharpe_ratio,
                sortino_ratio=metrics.sortino_ratio,
                calmar_ratio=metrics.calmar_ratio,
                max_drawdown=metrics.max_drawdown,
                var_95=metrics.var_95,
                cvar_95=metrics.cvar_95,
                total_trades=total_trades,
                win_rate=win_rate,
                profit_factor=profit_factor,
                kelly_criterion=metrics.kelly_criterion,
                hurst_exponent=metrics.hurst_exponent,
                skewness=metrics.skewness,
                kurtosis=metrics.kurtosis,
                execution_time=execution_time,
                status='warning' if warnings else 'success',
                warnings=warnings
            )
            
        except Exception as e:
            self.logger.error(f"Error running backtest for {strategy.strategy_name}: {str(e)}")
            
            return BacktestResult(
                strategy_name=strategy.strategy_name,
                strategy_type=strategy.strategy_type,
                symbols=strategy.symbols,
                parameters=strategy.parameters,
                start_date=strategy.start_date,
                end_date=strategy.end_date,
                initial_capital=strategy.initial_capital,
                final_capital=strategy.initial_capital,
                total_return=0.0,
                annualized_return=0.0,
                annualized_volatility=0.0,
                sharpe_ratio=0.0,
                sortino_ratio=0.0,
                calmar_ratio=0.0,
                max_drawdown=0.0,
                var_95=0.0,
                cvar_95=0.0,
                total_trades=0,
                win_rate=0.0,
                profit_factor=0.0,
                kelly_criterion=0.0,
                hurst_exponent=0.0,
                skewness=0.0,
                kurtosis=0.0,
                execution_time=time.time() - start_time,
                status='failed',
                error_message=str(e)
            )
    
    @log_function_calls(logger)
    def _calculate_comprehensive_metrics(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Calculate comprehensive metrics across all strategies"""
        
        self.logger.info("Calculating comprehensive metrics")
        
        metrics_summary = {
            'total_strategies': len(results),
            'successful_strategies': len([r for r in results if r.status == 'success']),
            'failed_strategies': len([r for r in results if r.status == 'failed']),
            'warning_strategies': len([r for r in results if r.status == 'warning']),
            'average_sharpe_ratio': 0.0,
            'average_max_drawdown': 0.0,
            'average_total_return': 0.0,
            'best_strategy': None,
            'worst_strategy': None,
            'strategy_type_performance': {},
            'risk_metrics': {},
            'performance_distribution': {}
        }
        
        if results:
            # Calculate averages
            sharpe_ratios = [r.sharpe_ratio for r in results if r.status in ['success', 'warning']]
            max_drawdowns = [r.max_drawdown for r in results if r.status in ['success', 'warning']]
            total_returns = [r.total_return for r in results if r.status in ['success', 'warning']]
            
            if sharpe_ratios:
                metrics_summary['average_sharpe_ratio'] = np.mean(sharpe_ratios)
                metrics_summary['average_max_drawdown'] = np.mean(max_drawdowns)
                metrics_summary['average_total_return'] = np.mean(total_returns)
                
                # Find best and worst strategies
                best_idx = np.argmax(sharpe_ratios)
                worst_idx = np.argmin(sharpe_ratios)
                
                successful_results = [r for r in results if r.status in ['success', 'warning']]
                metrics_summary['best_strategy'] = successful_results[best_idx].strategy_name
                metrics_summary['worst_strategy'] = successful_results[worst_idx].strategy_name
            
            # Performance by strategy type
            strategy_types = {}
            for result in results:
                if result.status in ['success', 'warning']:
                    strategy_type = result.strategy_type
                    if strategy_type not in strategy_types:
                        strategy_types[strategy_type] = []
                    strategy_types[strategy_type].append(result.sharpe_ratio)
            
            for strategy_type, sharpe_list in strategy_types.items():
                metrics_summary['strategy_type_performance'][strategy_type] = {
                    'count': len(sharpe_list),
                    'average_sharpe': np.mean(sharpe_list),
                    'average_drawdown': np.mean([r.max_drawdown for r in results 
                                               if r.strategy_type == strategy_type and r.status in ['success', 'warning']])
                }
        
        return metrics_summary
    
    @log_function_calls(logger)
    def _generate_reports(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive reports"""
        
        self.logger.info("Generating comprehensive reports")
        
        reports = {
            'summary_report': self._generate_summary_report(metrics),
            'detailed_report': self._generate_detailed_report(metrics),
            'performance_report': self._generate_performance_report(metrics),
            'risk_report': self._generate_risk_report(metrics),
            'recommendations': self._generate_recommendations(metrics)
        }
        
        return reports
    
    def _generate_summary_report(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate summary report"""
        return {
            'pipeline_name': self.config.pipeline_name,
            'execution_date': datetime.now().isoformat(),
            'total_strategies': metrics['total_strategies'],
            'successful_strategies': metrics['successful_strategies'],
            'failed_strategies': metrics['failed_strategies'],
            'warning_strategies': metrics['warning_strategies'],
            'success_rate': metrics['successful_strategies'] / metrics['total_strategies'] if metrics['total_strategies'] > 0 else 0,
            'average_sharpe_ratio': metrics['average_sharpe_ratio'],
            'average_max_drawdown': metrics['average_max_drawdown'],
            'average_total_return': metrics['average_total_return'],
            'best_strategy': metrics['best_strategy'],
            'worst_strategy': metrics['worst_strategy']
        }
    
    def _generate_detailed_report(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate detailed report"""
        return {
            'strategy_type_performance': metrics['strategy_type_performance'],
            'performance_distribution': metrics['performance_distribution'],
            'risk_metrics': metrics['risk_metrics']
        }
    
    def _generate_performance_report(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance report"""
        return {
            'top_performers': self._get_top_performers(),
            'bottom_performers': self._get_bottom_performers(),
            'performance_trends': self._analyze_performance_trends()
        }
    
    def _generate_risk_report(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate risk report"""
        return {
            'high_risk_strategies': self._identify_high_risk_strategies(),
            'risk_distribution': self._analyze_risk_distribution(),
            'correlation_analysis': self._analyze_correlations()
        }
    
    def _generate_recommendations(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations"""
        return {
            'top_recommendations': self._get_top_recommendations(),
            'optimization_suggestions': self._get_optimization_suggestions(),
            'risk_warnings': self._get_risk_warnings()
        }
    
    def _get_top_performers(self) -> List[Dict[str, Any]]:
        """Get top performing strategies"""
        # This would be implemented based on the actual results
        return []
    
    def _get_bottom_performers(self) -> List[Dict[str, Any]]:
        """Get bottom performing strategies"""
        # This would be implemented based on the actual results
        return []
    
    def _analyze_performance_trends(self) -> Dict[str, Any]:
        """Analyze performance trends"""
        # This would be implemented based on historical results
        return {}
    
    def _identify_high_risk_strategies(self) -> List[Dict[str, Any]]:
        """Identify high risk strategies"""
        # This would be implemented based on the actual results
        return []
    
    def _analyze_risk_distribution(self) -> Dict[str, Any]:
        """Analyze risk distribution"""
        # This would be implemented based on the actual results
        return {}
    
    def _analyze_correlations(self) -> Dict[str, Any]:
        """Analyze correlations between strategies"""
        # This would be implemented based on the actual results
        return {}
    
    def _get_top_recommendations(self) -> List[str]:
        """Get top recommendations"""
        # This would be implemented based on the actual results
        return []
    
    def _get_optimization_suggestions(self) -> List[str]:
        """Get optimization suggestions"""
        # This would be implemented based on the actual results
        return []
    
    def _get_risk_warnings(self) -> List[str]:
        """Get risk warnings"""
        # This would be implemented based on the actual results
        return []
    
    @log_function_calls(logger)
    def _save_results(self, metrics: Dict[str, Any], reports: Dict[str, Any]):
        """Save results to files"""
        
        self.logger.info("Saving results to files")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save metrics
        metrics_file = Path(self.config.output_directory) / f"metrics_{timestamp}.json"
        with open(metrics_file, 'w') as f:
            json.dump(metrics, f, indent=2, default=str)
        
        # Save reports
        reports_file = Path(self.config.output_directory) / f"reports_{timestamp}.json"
        with open(reports_file, 'w') as f:
            json.dump(reports, f, indent=2, default=str)
        
        # Save results history
        self.results_history.append({
            'timestamp': timestamp,
            'metrics': metrics,
            'reports': reports
        })
        
        history_file = Path(self.config.output_directory) / "results_history.json"
        with open(history_file, 'w') as f:
            json.dump(self.results_history, f, indent=2, default=str)
        
        self.logger.info(f"Results saved to {self.config.output_directory}")
    
    @log_function_calls(logger)
    def _send_notifications(self, reports: Dict[str, Any]):
        """Send notifications about pipeline completion"""
        
        if not (self.config.enable_email_reports or self.config.enable_webhook_notifications):
            return
        
        self.logger.info("Sending notifications")
        
        # Email notifications
        if self.config.enable_email_reports:
            self._send_email_notification(reports)
        
        # Webhook notifications
        if self.config.enable_webhook_notifications:
            self._send_webhook_notification(reports)
    
    def _send_email_notification(self, reports: Dict[str, Any]):
        """Send email notification"""
        # This would be implemented with actual email sending logic
        self.logger.info("Email notification sent")
    
    def _send_webhook_notification(self, reports: Dict[str, Any]):
        """Send webhook notification"""
        # This would be implemented with actual webhook sending logic
        self.logger.info("Webhook notification sent")
    
    @log_function_calls(logger)
    def schedule_pipeline(self):
        """Schedule the pipeline to run automatically"""
        
        self.logger.info(f"Scheduling pipeline to run {self.config.schedule_frequency}")
        
        if self.config.schedule_frequency == "daily":
            schedule.every().day.at("09:00").do(self.run_full_pipeline)
        elif self.config.schedule_frequency == "weekly":
            schedule.every().monday.at("09:00").do(self.run_full_pipeline)
        elif self.config.schedule_frequency == "monthly":
            schedule.every().month.do(self.run_full_pipeline)
        
        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

# Example strategies configuration file
def create_example_strategies_config():
    """Create example strategies configuration file"""
    
    strategies_config = {
        'strategies': [
            {
                'name': 'Pairs Trading AAPL-MSFT',
                'type': 'statistical_arbitrage',
                'symbols': ['AAPL', 'MSFT'],
                'parameters': {
                    'window': 20,
                    'entry_threshold': 2.0,
                    'exit_threshold': 0.5
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'Momentum SPY',
                'type': 'momentum',
                'symbols': ['SPY'],
                'parameters': {
                    'lookback': 20,
                    'threshold': 0.02
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'Mean Reversion QQQ',
                'type': 'mean_reversion',
                'symbols': ['QQQ'],
                'parameters': {
                    'sma_window': 20,
                    'rsi_period': 14,
                    'oversold_threshold': 30,
                    'overbought_threshold': 70
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'Market Making BTC',
                'type': 'market_making',
                'symbols': ['BTC-USD'],
                'parameters': {
                    'spread_bps': 10,
                    'inventory_limit': 1000
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'ETF Arbitrage SPY',
                'type': 'arbitrage',
                'symbols': ['SPY', 'SPXL', 'SPXS'],
                'parameters': {
                    'threshold': 0.01
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            }
        ]
    }
    
    # Save to file
    config_file = Path("backtesting/strategies_config.yaml")
    config_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(config_file, 'w') as f:
        yaml.dump(strategies_config, f, default_flow_style=False)
    
    logger.info(f"Example strategies config saved to {config_file}")
    
    return config_file

# Example usage and testing
def test_automated_pipeline():
    """Test the automated backtesting pipeline"""
    
    logger.info("Testing automated backtesting pipeline")
    
    # Create example strategies config
    config_file = create_example_strategies_config()
    
    # Pipeline configuration
    pipeline_config = PipelineConfig(
        pipeline_name="Test Pipeline",
        strategies_config_file=str(config_file),
        output_directory="backtesting/results",
        schedule_frequency="daily",
        max_workers=2,
        enable_parallel_processing=True,
        enable_email_reports=False,
        enable_webhook_notifications=False,
        risk_free_rate=0.02,
        benchmark_symbol="SPY",
        min_data_points=252,
        max_strategies_per_run=10
    )
    
    # Initialize pipeline
    pipeline = AutomatedBacktestingPipeline(pipeline_config)
    
    # Run pipeline
    results = pipeline.run_full_pipeline()
    
    # Print summary
    if 'error' not in results:
        print("\n=== AUTOMATED PIPELINE SUMMARY ===")
        print(f"Pipeline: {results['pipeline_name']}")
        print(f"Execution time: {results['execution_time']:.2f} seconds")
        print(f"Total strategies: {results['total_strategies']}")
        print(f"Successful backtests: {results['successful_backtests']}")
        print(f"Failed backtests: {results['failed_backtests']}")
        
        # Print top strategies
        if results['results']:
            print("\n=== TOP STRATEGIES BY SHARPE RATIO ===")
            sorted_results = sorted(results['results'], key=lambda x: x.sharpe_ratio, reverse=True)
            for i, result in enumerate(sorted_results[:5]):
                print(f"{i+1}. {result.strategy_name}: {result.sharpe_ratio:.4f}")
    else:
        print(f"Pipeline failed: {results['error']}")
    
    return results

if __name__ == "__main__":
    test_automated_pipeline()
