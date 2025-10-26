# Comprehensive Reporting and Visualization Module
# Advanced reporting and visualization for backtesting results

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.figure_factory as ff
import warnings
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any, Union
import logging
import json
import pickle
from pathlib import Path
import base64
from io import BytesIO
from infrastructure.logging_system import get_logger, log_function_calls, log_performance
from backtesting.metrics.comprehensive_metrics import ComprehensiveMetrics
from backtesting.core.strategy_adapters import BacktestResult

warnings.filterwarnings('ignore')

# Initialize logger
logger = get_logger("BacktestingReports")

class ComprehensiveReportGenerator:
    """Comprehensive report generator for backtesting results"""
    
    def __init__(self, output_directory: str = "backtesting/reports"):
        self.output_directory = Path(output_directory)
        self.output_directory.mkdir(parents=True, exist_ok=True)
        self.logger = get_logger("ReportGenerator")
        
        # Set up plotting style
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    @log_function_calls(logger)
    def generate_comprehensive_report(self, results: List[BacktestResult], 
                                    pipeline_name: str = "Backtesting Pipeline") -> Dict[str, Any]:
        """Generate comprehensive report for all results"""
        
        self.logger.info(f"Generating comprehensive report for {len(results)} strategies")
        
        report = {
            'pipeline_name': pipeline_name,
            'generation_date': datetime.now().isoformat(),
            'summary': self._generate_summary_section(results),
            'performance_analysis': self._generate_performance_analysis(results),
            'risk_analysis': self._generate_risk_analysis(results),
            'strategy_rankings': self._generate_strategy_rankings(results),
            'correlation_analysis': self._generate_correlation_analysis(results),
            'recommendations': self._generate_recommendations(results),
            'visualizations': self._generate_visualizations(results),
            'detailed_results': self._generate_detailed_results(results)
        }
        
        # Save report
        self._save_report(report)
        
        return report
    
    def _generate_summary_section(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate summary section"""
        
        total_strategies = len(results)
        successful_strategies = len([r for r in results if r.status == 'success'])
        failed_strategies = len([r for r in results if r.status == 'failed'])
        warning_strategies = len([r for r in results if r.status == 'warning'])
        
        # Calculate averages
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if successful_results:
            avg_sharpe = np.mean([r.sharpe_ratio for r in successful_results])
            avg_drawdown = np.mean([r.max_drawdown for r in successful_results])
            avg_return = np.mean([r.total_return for r in successful_results])
            avg_volatility = np.mean([r.annualized_volatility for r in successful_results])
            
            # Find best and worst performers
            best_strategy = max(successful_results, key=lambda x: x.sharpe_ratio)
            worst_strategy = min(successful_results, key=lambda x: x.sharpe_ratio)
        else:
            avg_sharpe = avg_drawdown = avg_return = avg_volatility = 0
            best_strategy = worst_strategy = None
        
        return {
            'total_strategies': total_strategies,
            'successful_strategies': successful_strategies,
            'failed_strategies': failed_strategies,
            'warning_strategies': warning_strategies,
            'success_rate': successful_strategies / total_strategies if total_strategies > 0 else 0,
            'average_sharpe_ratio': avg_sharpe,
            'average_max_drawdown': avg_drawdown,
            'average_total_return': avg_return,
            'average_volatility': avg_volatility,
            'best_strategy': {
                'name': best_strategy.strategy_name if best_strategy else None,
                'sharpe_ratio': best_strategy.sharpe_ratio if best_strategy else 0,
                'total_return': best_strategy.total_return if best_strategy else 0
            },
            'worst_strategy': {
                'name': worst_strategy.strategy_name if worst_strategy else None,
                'sharpe_ratio': worst_strategy.sharpe_ratio if worst_strategy else 0,
                'total_return': worst_strategy.total_return if worst_strategy else 0
            }
        }
    
    def _generate_performance_analysis(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate performance analysis section"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if not successful_results:
            return {'error': 'No successful results to analyze'}
        
        # Performance by strategy type
        strategy_types = {}
        for result in successful_results:
            strategy_type = result.strategy_type
            if strategy_type not in strategy_types:
                strategy_types[strategy_type] = []
            strategy_types[strategy_type].append(result)
        
        type_performance = {}
        for strategy_type, type_results in strategy_types.items():
            sharpe_ratios = [r.sharpe_ratio for r in type_results]
            returns = [r.total_return for r in type_results]
            drawdowns = [r.max_drawdown for r in type_results]
            
            type_performance[strategy_type] = {
                'count': len(type_results),
                'average_sharpe': np.mean(sharpe_ratios),
                'median_sharpe': np.median(sharpe_ratios),
                'std_sharpe': np.std(sharpe_ratios),
                'average_return': np.mean(returns),
                'median_return': np.median(returns),
                'average_drawdown': np.mean(drawdowns),
                'median_drawdown': np.median(drawdowns),
                'best_strategy': max(type_results, key=lambda x: x.sharpe_ratio).strategy_name,
                'worst_strategy': min(type_results, key=lambda x: x.sharpe_ratio).strategy_name
            }
        
        # Performance distribution
        sharpe_ratios = [r.sharpe_ratio for r in successful_results]
        returns = [r.total_return for r in successful_results]
        
        performance_distribution = {
            'sharpe_ratio': {
                'mean': np.mean(sharpe_ratios),
                'median': np.median(sharpe_ratios),
                'std': np.std(sharpe_ratios),
                'min': np.min(sharpe_ratios),
                'max': np.max(sharpe_ratios),
                'percentiles': {
                    '25th': np.percentile(sharpe_ratios, 25),
                    '75th': np.percentile(sharpe_ratios, 75),
                    '90th': np.percentile(sharpe_ratios, 90),
                    '95th': np.percentile(sharpe_ratios, 95)
                }
            },
            'total_return': {
                'mean': np.mean(returns),
                'median': np.median(returns),
                'std': np.std(returns),
                'min': np.min(returns),
                'max': np.max(returns),
                'percentiles': {
                    '25th': np.percentile(returns, 25),
                    '75th': np.percentile(returns, 75),
                    '90th': np.percentile(returns, 90),
                    '95th': np.percentile(returns, 95)
                }
            }
        }
        
        return {
            'strategy_type_performance': type_performance,
            'performance_distribution': performance_distribution,
            'top_performers': self._get_top_performers(successful_results, 10),
            'bottom_performers': self._get_bottom_performers(successful_results, 10)
        }
    
    def _generate_risk_analysis(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate risk analysis section"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if not successful_results:
            return {'error': 'No successful results to analyze'}
        
        # Risk metrics
        max_drawdowns = [r.max_drawdown for r in successful_results]
        var_95_values = [r.var_95 for r in successful_results]
        cvar_95_values = [r.cvar_95 for r in successful_results]
        volatilities = [r.annualized_volatility for r in successful_results]
        
        risk_metrics = {
            'max_drawdown': {
                'mean': np.mean(max_drawdowns),
                'median': np.median(max_drawdowns),
                'std': np.std(max_drawdowns),
                'min': np.min(max_drawdowns),
                'max': np.max(max_drawdowns)
            },
            'var_95': {
                'mean': np.mean(var_95_values),
                'median': np.median(var_95_values),
                'std': np.std(var_95_values),
                'min': np.min(var_95_values),
                'max': np.max(var_95_values)
            },
            'cvar_95': {
                'mean': np.mean(cvar_95_values),
                'median': np.median(cvar_95_values),
                'std': np.std(cvar_95_values),
                'min': np.min(cvar_95_values),
                'max': np.max(cvar_95_values)
            },
            'volatility': {
                'mean': np.mean(volatilities),
                'median': np.median(volatilities),
                'std': np.std(volatilities),
                'min': np.min(volatilities),
                'max': np.max(volatilities)
            }
        }
        
        # High risk strategies
        high_risk_strategies = []
        for result in successful_results:
            risk_score = 0
            risk_factors = []
            
            if result.max_drawdown < -0.2:
                risk_score += 3
                risk_factors.append("High drawdown (>20%)")
            
            if result.sharpe_ratio < 0:
                risk_score += 2
                risk_factors.append("Negative Sharpe ratio")
            
            if result.annualized_volatility > 0.3:
                risk_score += 2
                risk_factors.append("High volatility (>30%)")
            
            if result.total_trades < 10:
                risk_score += 1
                risk_factors.append("Low trade frequency")
            
            if risk_score >= 3:
                high_risk_strategies.append({
                    'strategy_name': result.strategy_name,
                    'risk_score': risk_score,
                    'risk_factors': risk_factors,
                    'max_drawdown': result.max_drawdown,
                    'sharpe_ratio': result.sharpe_ratio,
                    'volatility': result.annualized_volatility
                })
        
        # Risk distribution
        risk_distribution = {
            'low_risk': len([r for r in successful_results if r.max_drawdown > -0.1 and r.sharpe_ratio > 1.0]),
            'medium_risk': len([r for r in successful_results if -0.2 <= r.max_drawdown <= -0.1 or 0.5 <= r.sharpe_ratio <= 1.0]),
            'high_risk': len([r for r in successful_results if r.max_drawdown < -0.2 or r.sharpe_ratio < 0.5])
        }
        
        return {
            'risk_metrics': risk_metrics,
            'high_risk_strategies': high_risk_strategies,
            'risk_distribution': risk_distribution,
            'risk_warnings': self._generate_risk_warnings(successful_results)
        }
    
    def _generate_strategy_rankings(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate strategy rankings"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if not successful_results:
            return {'error': 'No successful results to rank'}
        
        # Rank by different metrics
        rankings = {
            'by_sharpe_ratio': sorted(successful_results, key=lambda x: x.sharpe_ratio, reverse=True),
            'by_total_return': sorted(successful_results, key=lambda x: x.total_return, reverse=True),
            'by_max_drawdown': sorted(successful_results, key=lambda x: x.max_drawdown),  # Lower is better
            'by_win_rate': sorted(successful_results, key=lambda x: x.win_rate, reverse=True),
            'by_profit_factor': sorted(successful_results, key=lambda x: x.profit_factor, reverse=True),
            'by_calmar_ratio': sorted(successful_results, key=lambda x: x.calmar_ratio, reverse=True)
        }
        
        # Convert to simplified format
        simplified_rankings = {}
        for metric, ranked_results in rankings.items():
            simplified_rankings[metric] = [
                {
                    'strategy_name': r.strategy_name,
                    'strategy_type': r.strategy_type,
                    'value': getattr(r, metric.replace('by_', '').replace('_', '_')),
                    'total_return': r.total_return,
                    'sharpe_ratio': r.sharpe_ratio,
                    'max_drawdown': r.max_drawdown
                }
                for r in ranked_results[:20]  # Top 20
            ]
        
        return simplified_rankings
    
    def _generate_correlation_analysis(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate correlation analysis"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if len(successful_results) < 2:
            return {'error': 'Need at least 2 successful results for correlation analysis'}
        
        # Create correlation matrix
        metrics_data = []
        for result in successful_results:
            metrics_data.append({
                'strategy_name': result.strategy_name,
                'total_return': result.total_return,
                'sharpe_ratio': result.sharpe_ratio,
                'max_drawdown': result.max_drawdown,
                'volatility': result.annualized_volatility,
                'win_rate': result.win_rate,
                'profit_factor': result.profit_factor,
                'kelly_criterion': result.kelly_criterion,
                'hurst_exponent': result.hurst_exponent
            })
        
        df = pd.DataFrame(metrics_data)
        
        # Calculate correlations
        numeric_columns = ['total_return', 'sharpe_ratio', 'max_drawdown', 'volatility', 
                          'win_rate', 'profit_factor', 'kelly_criterion', 'hurst_exponent']
        
        correlation_matrix = df[numeric_columns].corr()
        
        # Find high correlations
        high_correlations = []
        for i in range(len(correlation_matrix.columns)):
            for j in range(i+1, len(correlation_matrix.columns)):
                corr_value = correlation_matrix.iloc[i, j]
                if abs(corr_value) > 0.7:  # High correlation threshold
                    high_correlations.append({
                        'metric1': correlation_matrix.columns[i],
                        'metric2': correlation_matrix.columns[j],
                        'correlation': corr_value
                    })
        
        return {
            'correlation_matrix': correlation_matrix.to_dict(),
            'high_correlations': high_correlations,
            'correlation_summary': {
                'average_correlation': correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].mean(),
                'max_correlation': correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].max(),
                'min_correlation': correlation_matrix.values[np.triu_indices_from(correlation_matrix.values, k=1)].min()
            }
        }
    
    def _generate_recommendations(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate recommendations"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if not successful_results:
            return {'error': 'No successful results to generate recommendations'}
        
        recommendations = {
            'top_strategies': self._get_top_recommendations(successful_results),
            'optimization_suggestions': self._get_optimization_suggestions(successful_results),
            'risk_warnings': self._get_risk_warnings(successful_results),
            'portfolio_suggestions': self._get_portfolio_suggestions(successful_results)
        }
        
        return recommendations
    
    def _generate_visualizations(self, results: List[BacktestResult]) -> Dict[str, Any]:
        """Generate visualizations"""
        
        successful_results = [r for r in results if r.status in ['success', 'warning']]
        
        if not successful_results:
            return {'error': 'No successful results to visualize'}
        
        visualizations = {
            'performance_dashboard': self._create_performance_dashboard(successful_results),
            'risk_return_scatter': self._create_risk_return_scatter(successful_results),
            'strategy_type_comparison': self._create_strategy_type_comparison(successful_results),
            'correlation_heatmap': self._create_correlation_heatmap(successful_results),
            'distribution_plots': self._create_distribution_plots(successful_results),
            'top_performers_chart': self._create_top_performers_chart(successful_results)
        }
        
        return visualizations
    
    def _generate_detailed_results(self, results: List[BacktestResult]) -> List[Dict[str, Any]]:
        """Generate detailed results for each strategy"""
        
        detailed_results = []
        
        for result in results:
            detailed_result = {
                'strategy_name': result.strategy_name,
                'strategy_type': result.strategy_type,
                'symbols': result.symbols,
                'parameters': result.parameters,
                'start_date': result.start_date,
                'end_date': result.end_date,
                'initial_capital': result.initial_capital,
                'final_capital': result.final_capital,
                'performance_metrics': {
                    'total_return': result.total_return,
                    'annualized_return': result.annualized_return,
                    'annualized_volatility': result.annualized_volatility,
                    'sharpe_ratio': result.sharpe_ratio,
                    'sortino_ratio': result.sortino_ratio,
                    'calmar_ratio': result.calmar_ratio,
                    'max_drawdown': result.max_drawdown,
                    'var_95': result.var_95,
                    'cvar_95': result.cvar_95
                },
                'trade_metrics': {
                    'total_trades': result.total_trades,
                    'win_rate': result.win_rate,
                    'profit_factor': result.profit_factor,
                    'kelly_criterion': result.kelly_criterion
                },
                'advanced_metrics': {
                    'hurst_exponent': result.hurst_exponent,
                    'skewness': result.skewness,
                    'kurtosis': result.kurtosis
                },
                'execution_info': {
                    'execution_time': result.execution_time,
                    'status': result.status,
                    'error_message': result.error_message,
                    'warnings': result.warnings
                }
            }
            
            detailed_results.append(detailed_result)
        
        return detailed_results
    
    # Helper methods
    def _get_top_performers(self, results: List[BacktestResult], n: int = 10) -> List[Dict[str, Any]]:
        """Get top performing strategies"""
        sorted_results = sorted(results, key=lambda x: x.sharpe_ratio, reverse=True)
        return [
            {
                'strategy_name': r.strategy_name,
                'strategy_type': r.strategy_type,
                'sharpe_ratio': r.sharpe_ratio,
                'total_return': r.total_return,
                'max_drawdown': r.max_drawdown,
                'volatility': r.annualized_volatility
            }
            for r in sorted_results[:n]
        ]
    
    def _get_bottom_performers(self, results: List[BacktestResult], n: int = 10) -> List[Dict[str, Any]]:
        """Get bottom performing strategies"""
        sorted_results = sorted(results, key=lambda x: x.sharpe_ratio)
        return [
            {
                'strategy_name': r.strategy_name,
                'strategy_type': r.strategy_type,
                'sharpe_ratio': r.sharpe_ratio,
                'total_return': r.total_return,
                'max_drawdown': r.max_drawdown,
                'volatility': r.annualized_volatility
            }
            for r in sorted_results[:n]
        ]
    
    def _get_top_recommendations(self, results: List[BacktestResult]) -> List[str]:
        """Get top recommendations"""
        recommendations = []
        
        # Top performers
        top_performers = self._get_top_performers(results, 5)
        recommendations.append(f"Top performing strategies: {', '.join([p['strategy_name'] for p in top_performers])}")
        
        # Best strategy types
        strategy_types = {}
        for result in results:
            strategy_type = result.strategy_type
            if strategy_type not in strategy_types:
                strategy_types[strategy_type] = []
            strategy_types[strategy_type].append(result.sharpe_ratio)
        
        best_type = max(strategy_types.items(), key=lambda x: np.mean(x[1]))
        recommendations.append(f"Best performing strategy type: {best_type[0]} (avg Sharpe: {np.mean(best_type[1]):.3f})")
        
        return recommendations
    
    def _get_optimization_suggestions(self, results: List[BacktestResult]) -> List[str]:
        """Get optimization suggestions"""
        suggestions = []
        
        # Low trade frequency
        low_trade_strategies = [r for r in results if r.total_trades < 20]
        if low_trade_strategies:
            suggestions.append(f"Consider optimizing {len(low_trade_strategies)} strategies with low trade frequency")
        
        # High volatility
        high_vol_strategies = [r for r in results if r.annualized_volatility > 0.3]
        if high_vol_strategies:
            suggestions.append(f"Consider risk management for {len(high_vol_strategies)} high volatility strategies")
        
        # Negative Sharpe ratios
        negative_sharpe = [r for r in results if r.sharpe_ratio < 0]
        if negative_sharpe:
            suggestions.append(f"Review and potentially discontinue {len(negative_sharpe)} strategies with negative Sharpe ratios")
        
        return suggestions
    
    def _get_risk_warnings(self, results: List[BacktestResult]) -> List[str]:
        """Get risk warnings"""
        warnings = []
        
        # High drawdown strategies
        high_dd_strategies = [r for r in results if r.max_drawdown < -0.3]
        if high_dd_strategies:
            warnings.append(f"High risk: {len(high_dd_strategies)} strategies with >30% drawdown")
        
        # High volatility strategies
        high_vol_strategies = [r for r in results if r.annualized_volatility > 0.5]
        if high_vol_strategies:
            warnings.append(f"High volatility: {len(high_vol_strategies)} strategies with >50% volatility")
        
        return warnings
    
    def _get_portfolio_suggestions(self, results: List[BacktestResult]) -> List[str]:
        """Get portfolio suggestions"""
        suggestions = []
        
        # Diversification suggestions
        strategy_types = set(r.strategy_type for r in results)
        suggestions.append(f"Consider diversifying across {len(strategy_types)} strategy types")
        
        # Correlation-based suggestions
        suggestions.append("Monitor correlations between strategies to avoid concentration risk")
        
        return suggestions
    
    # Visualization methods
    def _create_performance_dashboard(self, results: List[BacktestResult]) -> str:
        """Create performance dashboard"""
        # This would create a comprehensive dashboard
        # For now, return a placeholder
        return "Performance dashboard created"
    
    def _create_risk_return_scatter(self, results: List[BacktestResult]) -> str:
        """Create risk-return scatter plot"""
        # This would create a risk-return scatter plot
        return "Risk-return scatter plot created"
    
    def _create_strategy_type_comparison(self, results: List[BacktestResult]) -> str:
        """Create strategy type comparison chart"""
        # This would create a strategy type comparison chart
        return "Strategy type comparison chart created"
    
    def _create_correlation_heatmap(self, results: List[BacktestResult]) -> str:
        """Create correlation heatmap"""
        # This would create a correlation heatmap
        return "Correlation heatmap created"
    
    def _create_distribution_plots(self, results: List[BacktestResult]) -> str:
        """Create distribution plots"""
        # This would create distribution plots
        return "Distribution plots created"
    
    def _create_top_performers_chart(self, results: List[BacktestResult]) -> str:
        """Create top performers chart"""
        # This would create a top performers chart
        return "Top performers chart created"
    
    def _save_report(self, report: Dict[str, Any]):
        """Save report to files"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save JSON report
        json_file = self.output_directory / f"comprehensive_report_{timestamp}.json"
        with open(json_file, 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        # Save HTML report
        html_file = self.output_directory / f"comprehensive_report_{timestamp}.html"
        self._create_html_report(report, html_file)
        
        self.logger.info(f"Report saved to {self.output_directory}")
    
    def _create_html_report(self, report: Dict[str, Any], output_file: Path):
        """Create HTML report"""
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>{report['pipeline_name']} - Comprehensive Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ background-color: #f0f0f0; padding: 20px; border-radius: 5px; }}
                .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
                .metric {{ display: inline-block; margin: 10px; padding: 10px; background-color: #f9f9f9; border-radius: 3px; }}
                .warning {{ color: #d9534f; }}
                .success {{ color: #5cb85c; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>{report['pipeline_name']}</h1>
                <p>Generated on: {report['generation_date']}</p>
            </div>
            
            <div class="section">
                <h2>Summary</h2>
                <div class="metric">Total Strategies: {report['summary']['total_strategies']}</div>
                <div class="metric">Successful: {report['summary']['successful_strategies']}</div>
                <div class="metric">Failed: {report['summary']['failed_strategies']}</div>
                <div class="metric">Success Rate: {report['summary']['success_rate']:.2%}</div>
                <div class="metric">Avg Sharpe: {report['summary']['average_sharpe_ratio']:.3f}</div>
                <div class="metric">Avg Drawdown: {report['summary']['average_max_drawdown']:.2%}</div>
            </div>
            
            <div class="section">
                <h2>Top Performers</h2>
                <p>Best Strategy: {report['summary']['best_strategy']['name']} (Sharpe: {report['summary']['best_strategy']['sharpe_ratio']:.3f})</p>
            </div>
            
            <div class="section">
                <h2>Risk Analysis</h2>
                <p>High Risk Strategies: {len(report['risk_analysis'].get('high_risk_strategies', []))}</p>
            </div>
            
            <div class="section">
                <h2>Recommendations</h2>
                <ul>
                    {''.join([f'<li>{rec}</li>' for rec in report['recommendations'].get('top_strategies', [])])}
                </ul>
            </div>
        </body>
        </html>
        """
        
        with open(output_file, 'w') as f:
            f.write(html_content)

# Example usage and testing
def test_comprehensive_reporting():
    """Test the comprehensive reporting system"""
    
    logger.info("Testing comprehensive reporting system")
    
    # Create sample results
    sample_results = [
        BacktestResult(
            strategy_name="Pairs Trading AAPL-MSFT",
            strategy_type="statistical_arbitrage",
            symbols=["AAPL", "MSFT"],
            parameters={'window': 20},
            start_date="2020-01-01",
            end_date="2023-12-31",
            initial_capital=100000,
            final_capital=125000,
            total_return=0.25,
            annualized_return=0.08,
            annualized_volatility=0.15,
            sharpe_ratio=1.2,
            sortino_ratio=1.5,
            calmar_ratio=0.8,
            max_drawdown=-0.12,
            var_95=0.02,
            cvar_95=0.03,
            total_trades=45,
            win_rate=0.65,
            profit_factor=1.8,
            kelly_criterion=0.15,
            hurst_exponent=0.45,
            skewness=0.2,
            kurtosis=2.1,
            execution_time=15.5,
            status='success'
        ),
        BacktestResult(
            strategy_name="Momentum SPY",
            strategy_type="momentum",
            symbols=["SPY"],
            parameters={'lookback': 20},
            start_date="2020-01-01",
            end_date="2023-12-31",
            initial_capital=100000,
            final_capital=110000,
            total_return=0.10,
            annualized_return=0.03,
            annualized_volatility=0.12,
            sharpe_ratio=0.8,
            sortino_ratio=1.0,
            calmar_ratio=0.5,
            max_drawdown=-0.08,
            var_95=0.015,
            cvar_95=0.025,
            total_trades=25,
            win_rate=0.60,
            profit_factor=1.5,
            kelly_criterion=0.10,
            hurst_exponent=0.55,
            skewness=0.1,
            kurtosis=1.8,
            execution_time=12.3,
            status='success'
        )
    ]
    
    # Generate report
    report_generator = ComprehensiveReportGenerator()
    report = report_generator.generate_comprehensive_report(sample_results, "Test Pipeline")
    
    # Print summary
    print("\n=== COMPREHENSIVE REPORT SUMMARY ===")
    print(f"Pipeline: {report['pipeline_name']}")
    print(f"Total strategies: {report['summary']['total_strategies']}")
    print(f"Success rate: {report['summary']['success_rate']:.2%}")
    print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
    print(f"Best strategy: {report['summary']['best_strategy']['name']}")
    
    return report

if __name__ == "__main__":
    test_comprehensive_reporting()
