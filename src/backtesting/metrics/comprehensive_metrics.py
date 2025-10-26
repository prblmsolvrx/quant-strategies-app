# Comprehensive Quantitative Metrics Module
# All quantitative finance metrics for backtesting analysis

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from scipy import stats
from scipy.optimize import minimize
import warnings
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
import logging
from datetime import datetime, timedelta
import talib
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

warnings.filterwarnings('ignore')

# Initialize logger
logger = get_logger("QuantitativeMetrics")

@dataclass
class ComprehensiveMetrics:
    """Comprehensive quantitative metrics container"""
    
    # Basic Performance Metrics
    total_return: float = 0.0
    annualized_return: float = 0.0
    annualized_volatility: float = 0.0
    cumulative_return: float = 0.0
    
    # Risk-Adjusted Returns
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    omega_ratio: float = 0.0
    sterling_ratio: float = 0.0
    burke_ratio: float = 0.0
    kappa_ratio: float = 0.0
    gain_to_pain_ratio: float = 0.0
    common_sense_ratio: float = 0.0
    
    # Risk Metrics
    max_drawdown: float = 0.0
    max_drawdown_duration: int = 0
    average_drawdown: float = 0.0
    drawdown_frequency: float = 0.0
    var_95: float = 0.0
    var_99: float = 0.0
    cvar_95: float = 0.0
    cvar_99: float = 0.0
    expected_shortfall: float = 0.0
    
    # Drawdown Analysis
    drawdown_periods: List[Dict] = field(default_factory=list)
    recovery_periods: List[Dict] = field(default_factory=list)
    underwater_periods: List[Dict] = field(default_factory=list)
    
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
    average_trade_duration: float = 0.0
    expectancy: float = 0.0
    
    # Advanced Risk Metrics
    kelly_criterion: float = 0.0
    hurst_exponent: float = 0.0
    skewness: float = 0.0
    kurtosis: float = 0.0
    jarque_bera_stat: float = 0.0
    jarque_bera_pvalue: float = 0.0
    
    # Tail Risk Metrics
    tail_ratio: float = 0.0
    tail_ratio_95: float = 0.0
    tail_ratio_99: float = 0.0
    conditional_drawdown_at_risk: float = 0.0
    maximum_adverse_excursion: float = 0.0
    maximum_favorable_excursion: float = 0.0
    
    # Stability and Consistency Metrics
    ulcer_index: float = 0.0
    stability_of_returns: float = 0.0
    consistency: float = 0.0
    predictability: float = 0.0
    autocorrelation: float = 0.0
    ljung_box_stat: float = 0.0
    ljung_box_pvalue: float = 0.0
    
    # Benchmark Comparison
    alpha: float = 0.0
    beta: float = 0.0
    tracking_error: float = 0.0
    information_ratio: float = 0.0
    treynor_ratio: float = 0.0
    jensen_alpha: float = 0.0
    
    # Regime Analysis
    bull_market_return: float = 0.0
    bear_market_return: float = 0.0
    sideways_market_return: float = 0.0
    bull_market_sharpe: float = 0.0
    bear_market_sharpe: float = 0.0
    sideways_market_sharpe: float = 0.0
    
    # Market Microstructure Metrics
    bid_ask_spread: float = 0.0
    market_impact: float = 0.0
    implementation_shortfall: float = 0.0
    volume_weighted_average_price: float = 0.0
    
    # Portfolio Metrics
    diversification_ratio: float = 0.0
    concentration_risk: float = 0.0
    herfindahl_index: float = 0.0
    effective_number_of_positions: float = 0.0
    
    # Time Series Metrics
    half_life: float = 0.0
    mean_reversion_speed: float = 0.0
    cointegration_strength: float = 0.0
    stationarity_test_stat: float = 0.0
    stationarity_test_pvalue: float = 0.0

class QuantitativeMetricsCalculator:
    """Comprehensive quantitative metrics calculator"""
    
    def __init__(self, risk_free_rate: float = 0.02, benchmark_returns: Optional[pd.Series] = None):
        self.risk_free_rate = risk_free_rate
        self.benchmark_returns = benchmark_returns
        self.logger = get_logger("QuantitativeMetricsCalculator")
    
    @log_function_calls(logger)
    def calculate_all_metrics(self, returns: pd.Series, prices: Optional[pd.Series] = None,
                            trades: Optional[List[Dict]] = None) -> ComprehensiveMetrics:
        """Calculate all quantitative metrics"""
        
        metrics = ComprehensiveMetrics()
        
        try:
            # Basic performance metrics
            self._calculate_basic_metrics(returns, metrics)
            
            # Risk-adjusted returns
            self._calculate_risk_adjusted_returns(returns, metrics)
            
            # Risk metrics
            self._calculate_risk_metrics(returns, metrics)
            
            # Drawdown analysis
            self._calculate_drawdown_analysis(returns, metrics)
            
            # Trade analysis
            if trades:
                self._calculate_trade_analysis(trades, metrics)
            
            # Advanced risk metrics
            self._calculate_advanced_risk_metrics(returns, metrics)
            
            # Tail risk metrics
            self._calculate_tail_risk_metrics(returns, metrics)
            
            # Stability and consistency metrics
            self._calculate_stability_metrics(returns, metrics)
            
            # Benchmark comparison
            if self.benchmark_returns is not None:
                self._calculate_benchmark_metrics(returns, metrics)
            
            # Regime analysis
            if self.benchmark_returns is not None:
                self._calculate_regime_analysis(returns, metrics)
            
            # Time series metrics
            self._calculate_time_series_metrics(returns, metrics)
            
            self.logger.info(f"Calculated {len([m for m in metrics.__dict__.values() if m != 0])} quantitative metrics")
            
        except Exception as e:
            self.logger.error(f"Error calculating metrics: {str(e)}")
        
        return metrics
    
    def _calculate_basic_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate basic performance metrics"""
        metrics.total_return = (1 + returns).prod() - 1
        metrics.annualized_return = (1 + returns).prod() ** (252 / len(returns)) - 1
        metrics.annualized_volatility = returns.std() * np.sqrt(252)
        metrics.cumulative_return = metrics.total_return
    
    def _calculate_risk_adjusted_returns(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate risk-adjusted return metrics"""
        excess_returns = returns - self.risk_free_rate / 252
        
        # Sharpe ratio
        metrics.sharpe_ratio = excess_returns.mean() / returns.std() * np.sqrt(252)
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        downside_std = downside_returns.std() if len(downside_returns) > 0 else 0
        metrics.sortino_ratio = excess_returns.mean() / downside_std * np.sqrt(252) if downside_std > 0 else 0
        
        # Calmar ratio
        metrics.calmar_ratio = metrics.annualized_return / abs(metrics.max_drawdown) if metrics.max_drawdown != 0 else 0
        
        # Omega ratio
        threshold = self.risk_free_rate / 252
        gains = returns[returns > threshold] - threshold
        losses = threshold - returns[returns <= threshold]
        metrics.omega_ratio = gains.sum() / losses.sum() if losses.sum() > 0 else np.inf
        
        # Sterling ratio
        avg_dd = self._calculate_average_drawdown(returns)
        metrics.sterling_ratio = metrics.annualized_return / abs(avg_dd) if avg_dd != 0 else 0
        
        # Burke ratio
        dd_squared = self._calculate_drawdown_squared_sum(returns)
        metrics.burke_ratio = metrics.annualized_return / np.sqrt(dd_squared) if dd_squared > 0 else 0
        
        # Kappa ratio
        metrics.kappa_ratio = self._calculate_kappa_ratio(returns, 3)  # Third moment
        
        # Gain to pain ratio
        gains = returns[returns > 0].sum()
        losses = abs(returns[returns < 0].sum())
        metrics.gain_to_pain_ratio = gains / losses if losses > 0 else np.inf
        
        # Common sense ratio
        metrics.common_sense_ratio = metrics.annualized_return / abs(metrics.max_drawdown) if metrics.max_drawdown != 0 else 0
    
    def _calculate_risk_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate risk metrics"""
        # Maximum drawdown
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        metrics.max_drawdown = drawdown.min()
        
        # VaR and CVaR
        metrics.var_95, metrics.cvar_95 = self._calculate_var_cvar(returns, 0.05)
        metrics.var_99, metrics.cvar_99 = self._calculate_var_cvar(returns, 0.01)
        
        # Expected shortfall
        metrics.expected_shortfall = metrics.cvar_95
    
    def _calculate_drawdown_analysis(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate drawdown analysis"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        
        # Drawdown periods
        metrics.drawdown_periods = self._identify_drawdown_periods(drawdown)
        
        # Maximum drawdown duration
        if metrics.drawdown_periods:
            metrics.max_drawdown_duration = max([period['duration'] for period in metrics.drawdown_periods])
        
        # Average drawdown
        metrics.average_drawdown = np.mean([period['max_drawdown'] for period in metrics.drawdown_periods]) if metrics.drawdown_periods else 0
        
        # Drawdown frequency
        metrics.drawdown_frequency = len(metrics.drawdown_periods) / len(returns) * 252  # Annualized
    
    def _calculate_trade_analysis(self, trades: List[Dict], metrics: ComprehensiveMetrics):
        """Calculate trade analysis metrics"""
        if not trades:
            return
        
        metrics.total_trades = len(trades)
        
        # Separate winning and losing trades
        winning_trades = [t for t in trades if t.get('pnl', 0) > 0]
        losing_trades = [t for t in trades if t.get('pnl', 0) < 0]
        
        metrics.winning_trades = len(winning_trades)
        metrics.losing_trades = len(losing_trades)
        metrics.win_rate = metrics.winning_trades / metrics.total_trades if metrics.total_trades > 0 else 0
        
        # Profit factor
        gross_profit = sum([t.get('pnl', 0) for t in winning_trades])
        gross_loss = abs(sum([t.get('pnl', 0) for t in losing_trades]))
        metrics.profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
        
        # Average win/loss
        metrics.average_win = np.mean([t.get('pnl', 0) for t in winning_trades]) if winning_trades else 0
        metrics.average_loss = np.mean([t.get('pnl', 0) for t in losing_trades]) if losing_trades else 0
        
        # Largest win/loss
        metrics.largest_win = max([t.get('pnl', 0) for t in winning_trades], default=0)
        metrics.largest_loss = min([t.get('pnl', 0) for t in losing_trades], default=0)
        
        # Expectancy
        metrics.expectancy = metrics.win_rate * metrics.average_win + (1 - metrics.win_rate) * metrics.average_loss
        
        # Average trade duration
        durations = [t.get('duration', 0) for t in trades if t.get('duration') is not None]
        metrics.average_trade_duration = np.mean(durations) if durations else 0
    
    def _calculate_advanced_risk_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate advanced risk metrics"""
        # Kelly criterion
        metrics.kelly_criterion = self._calculate_kelly_criterion(returns)
        
        # Hurst exponent
        metrics.hurst_exponent = self._calculate_hurst_exponent(returns)
        
        # Skewness and kurtosis
        metrics.skewness = stats.skew(returns)
        metrics.kurtosis = stats.kurtosis(returns)
        
        # Jarque-Bera test
        jb_stat, jb_pvalue = stats.jarque_bera(returns)
        metrics.jarque_bera_stat = jb_stat
        metrics.jarque_bera_pvalue = jb_pvalue
    
    def _calculate_tail_risk_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate tail risk metrics"""
        # Tail ratio
        metrics.tail_ratio = self._calculate_tail_ratio(returns)
        metrics.tail_ratio_95 = self._calculate_tail_ratio(returns, 0.95)
        metrics.tail_ratio_99 = self._calculate_tail_ratio(returns, 0.99)
        
        # Conditional drawdown at risk
        metrics.conditional_drawdown_at_risk = self._calculate_conditional_drawdown_at_risk(returns)
    
    def _calculate_stability_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate stability and consistency metrics"""
        # Ulcer index
        metrics.ulcer_index = self._calculate_ulcer_index(returns)
        
        # Stability of returns
        metrics.stability_of_returns = self._calculate_stability_of_returns(returns)
        
        # Consistency
        metrics.consistency = self._calculate_consistency(returns)
        
        # Predictability (autocorrelation)
        metrics.autocorrelation = returns.autocorr(lag=1)
        metrics.predictability = abs(metrics.autocorrelation) if not np.isnan(metrics.autocorrelation) else 0
        
        # Ljung-Box test
        try:
            from statsmodels.stats.diagnostic import acorr_ljungbox
            lb_result = acorr_ljungbox(returns, lags=10, return_df=True)
            metrics.ljung_box_stat = lb_result['lb_stat'].iloc[-1]
            metrics.ljung_box_pvalue = lb_result['lb_pvalue'].iloc[-1]
        except:
            metrics.ljung_box_stat = 0
            metrics.ljung_box_pvalue = 1
    
    def _calculate_benchmark_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate benchmark comparison metrics"""
        try:
            # Align returns
            common_index = returns.index.intersection(self.benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = self.benchmark_returns.loc[common_index]
            
            # Alpha and beta
            covariance = np.cov(returns_aligned, benchmark_aligned)[0, 1]
            benchmark_variance = np.var(benchmark_aligned)
            metrics.beta = covariance / benchmark_variance if benchmark_variance > 0 else 0
            metrics.alpha = returns_aligned.mean() - metrics.beta * benchmark_aligned.mean()
            
            # Tracking error
            excess_returns = returns_aligned - benchmark_aligned
            metrics.tracking_error = excess_returns.std() * np.sqrt(252)
            
            # Information ratio
            metrics.information_ratio = excess_returns.mean() / metrics.tracking_error * np.sqrt(252) if metrics.tracking_error > 0 else 0
            
            # Treynor ratio
            metrics.treynor_ratio = metrics.annualized_return / metrics.beta if metrics.beta != 0 else 0
            
            # Jensen's alpha
            metrics.jensen_alpha = metrics.alpha * 252  # Annualized
            
        except Exception as e:
            self.logger.warning(f"Error calculating benchmark metrics: {str(e)}")
    
    def _calculate_regime_analysis(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate regime analysis metrics"""
        try:
            common_index = returns.index.intersection(self.benchmark_returns.index)
            returns_aligned = returns.loc[common_index]
            benchmark_aligned = self.benchmark_returns.loc[common_index]
            
            # Define regimes
            bull_periods = benchmark_aligned > benchmark_aligned.quantile(0.6)
            bear_periods = benchmark_aligned < benchmark_aligned.quantile(0.4)
            sideways_periods = ~(bull_periods | bear_periods)
            
            # Calculate returns by regime
            metrics.bull_market_return = returns_aligned[bull_periods].mean() * 252 if bull_periods.sum() > 0 else 0
            metrics.bear_market_return = returns_aligned[bear_periods].mean() * 252 if bear_periods.sum() > 0 else 0
            metrics.sideways_market_return = returns_aligned[sideways_periods].mean() * 252 if sideways_periods.sum() > 0 else 0
            
            # Calculate Sharpe ratios by regime
            metrics.bull_market_sharpe = self._calculate_regime_sharpe(returns_aligned[bull_periods]) if bull_periods.sum() > 0 else 0
            metrics.bear_market_sharpe = self._calculate_regime_sharpe(returns_aligned[bear_periods]) if bear_periods.sum() > 0 else 0
            metrics.sideways_market_sharpe = self._calculate_regime_sharpe(returns_aligned[sideways_periods]) if sideways_periods.sum() > 0 else 0
            
        except Exception as e:
            self.logger.warning(f"Error calculating regime analysis: {str(e)}")
    
    def _calculate_time_series_metrics(self, returns: pd.Series, metrics: ComprehensiveMetrics):
        """Calculate time series metrics"""
        try:
            # Half-life of mean reversion
            metrics.half_life = self._calculate_half_life(returns)
            
            # Mean reversion speed
            metrics.mean_reversion_speed = self._calculate_mean_reversion_speed(returns)
            
            # Stationarity test
            from statsmodels.tsa.stattools import adfuller
            adf_stat, adf_pvalue = adfuller(returns.dropna())
            metrics.stationarity_test_stat = adf_stat
            metrics.stationarity_test_pvalue = adf_pvalue
            
        except Exception as e:
            self.logger.warning(f"Error calculating time series metrics: {str(e)}")
    
    # Helper methods
    def _calculate_var_cvar(self, returns: pd.Series, confidence_level: float) -> Tuple[float, float]:
        """Calculate VaR and CVaR"""
        sorted_returns = returns.sort_values()
        var_index = int(confidence_level * len(sorted_returns))
        var = abs(sorted_returns.iloc[var_index])
        
        tail_returns = sorted_returns.iloc[:var_index]
        cvar = abs(tail_returns).mean() if len(tail_returns) > 0 else var
        
        return var, cvar
    
    def _identify_drawdown_periods(self, drawdown: pd.Series) -> List[Dict]:
        """Identify drawdown periods"""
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
    
    def _calculate_average_drawdown(self, returns: pd.Series) -> float:
        """Calculate average drawdown"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        return drawdown.mean()
    
    def _calculate_drawdown_squared_sum(self, returns: pd.Series) -> float:
        """Calculate sum of squared drawdowns"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        return (drawdown ** 2).sum()
    
    def _calculate_kappa_ratio(self, returns: pd.Series, moment: int) -> float:
        """Calculate Kappa ratio"""
        excess_returns = returns - self.risk_free_rate / 252
        downside_returns = returns[returns < 0]
        
        if len(downside_returns) == 0:
            return 0
        
        downside_deviation = (downside_returns ** moment).mean() ** (1/moment)
        return excess_returns.mean() / downside_deviation * np.sqrt(252) if downside_deviation > 0 else 0
    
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
            from infrastructure.mathematical_foundations import calculate_hurst_exponent
            return calculate_hurst_exponent(returns)
        except:
            return 0.5
    
    def _calculate_tail_ratio(self, returns: pd.Series, confidence_level: float = 0.95) -> float:
        """Calculate tail ratio"""
        var_95 = self._calculate_var_cvar(returns, 1 - confidence_level)[0]
        var_99 = self._calculate_var_cvar(returns, 0.01)[0]
        return var_95 / var_99 if var_99 != 0 else 0
    
    def _calculate_conditional_drawdown_at_risk(self, returns: pd.Series) -> float:
        """Calculate conditional drawdown at risk"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        
        # Get the worst 5% of drawdowns
        worst_drawdowns = drawdown[drawdown < drawdown.quantile(0.05)]
        return worst_drawdowns.mean() if len(worst_drawdowns) > 0 else 0
    
    def _calculate_ulcer_index(self, returns: pd.Series) -> float:
        """Calculate Ulcer Index"""
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        return np.sqrt((drawdown ** 2).mean()) * 100
    
    def _calculate_stability_of_returns(self, returns: pd.Series) -> float:
        """Calculate stability of returns"""
        rolling_vol = returns.rolling(30).std()
        return 1 - rolling_vol.std() / rolling_vol.mean() if rolling_vol.mean() > 0 else 0
    
    def _calculate_consistency(self, returns: pd.Series) -> float:
        """Calculate consistency of returns"""
        positive_periods = (returns > 0).sum()
        total_periods = len(returns)
        return positive_periods / total_periods
    
    def _calculate_regime_sharpe(self, regime_returns: pd.Series) -> float:
        """Calculate Sharpe ratio for a specific regime"""
        if len(regime_returns) == 0:
            return 0
        
        excess_returns = regime_returns - self.risk_free_rate / 252
        return excess_returns.mean() / regime_returns.std() * np.sqrt(252) if regime_returns.std() > 0 else 0
    
    def _calculate_half_life(self, returns: pd.Series) -> float:
        """Calculate half-life of mean reversion"""
        try:
            from infrastructure.mathematical_foundations import calculate_half_life
            return calculate_half_life(returns)
        except:
            return np.nan
    
    def _calculate_mean_reversion_speed(self, returns: pd.Series) -> float:
        """Calculate mean reversion speed"""
        try:
            # Simple AR(1) model
            lagged_returns = returns.shift(1).dropna()
            current_returns = returns.iloc[1:]
            
            if len(lagged_returns) == 0 or len(current_returns) == 0:
                return 0
            
            # Linear regression
            slope, intercept, r_value, p_value, std_err = stats.linregress(lagged_returns, current_returns)
            
            # Mean reversion speed is the negative of the slope
            return -slope if slope < 0 else 0
            
        except:
            return 0

class MetricsVisualizer:
    """Visualization tools for quantitative metrics"""
    
    def __init__(self):
        self.logger = get_logger("MetricsVisualizer")
    
    @log_function_calls(logger)
    def create_performance_dashboard(self, metrics: ComprehensiveMetrics, 
                                    returns: pd.Series, title: str = "Performance Dashboard") -> go.Figure:
        """Create comprehensive performance dashboard"""
        
        # Create subplots
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=[
                'Cumulative Returns', 'Drawdown',
                'Rolling Sharpe Ratio', 'Rolling Volatility',
                'Return Distribution', 'Risk-Return Scatter'
            ],
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Cumulative returns
        cumulative_returns = (1 + returns).cumprod()
        fig.add_trace(
            go.Scatter(x=cumulative_returns.index, y=cumulative_returns.values,
                      name='Cumulative Returns', line=dict(color='blue')),
            row=1, col=1
        )
        
        # Drawdown
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        fig.add_trace(
            go.Scatter(x=drawdown.index, y=drawdown.values,
                      name='Drawdown', fill='tonexty', line=dict(color='red')),
            row=1, col=2
        )
        
        # Rolling Sharpe ratio
        rolling_sharpe = returns.rolling(252).mean() / returns.rolling(252).std() * np.sqrt(252)
        fig.add_trace(
            go.Scatter(x=rolling_sharpe.index, y=rolling_sharpe.values,
                      name='Rolling Sharpe', line=dict(color='green')),
            row=2, col=1
        )
        
        # Rolling volatility
        rolling_vol = returns.rolling(30).std() * np.sqrt(252)
        fig.add_trace(
            go.Scatter(x=rolling_vol.index, y=rolling_vol.values,
                      name='Rolling Volatility', line=dict(color='orange')),
            row=2, col=2
        )
        
        # Return distribution
        fig.add_trace(
            go.Histogram(x=returns.values, name='Return Distribution', nbinsx=50),
            row=3, col=1
        )
        
        # Risk-return scatter (if we have multiple strategies)
        # This would be populated with multiple strategy data
        fig.add_trace(
            go.Scatter(x=[metrics.annualized_volatility], y=[metrics.annualized_return],
                      mode='markers', name='Risk-Return', marker=dict(size=10, color='purple')),
            row=3, col=2
        )
        
        # Update layout
        fig.update_layout(
            title=title,
            height=1200,
            showlegend=True
        )
        
        return fig
    
    @log_function_calls(logger)
    def create_metrics_summary_table(self, metrics: ComprehensiveMetrics) -> go.Figure:
        """Create metrics summary table"""
        
        # Prepare metrics data
        metrics_data = {
            'Metric': [
                'Total Return', 'Annualized Return', 'Annualized Volatility',
                'Sharpe Ratio', 'Sortino Ratio', 'Calmar Ratio', 'Omega Ratio',
                'Max Drawdown', 'VaR (95%)', 'CVaR (95%)',
                'Win Rate', 'Profit Factor', 'Kelly Criterion',
                'Skewness', 'Kurtosis', 'Hurst Exponent'
            ],
            'Value': [
                f"{metrics.total_return:.4f}",
                f"{metrics.annualized_return:.4f}",
                f"{metrics.annualized_volatility:.4f}",
                f"{metrics.sharpe_ratio:.4f}",
                f"{metrics.sortino_ratio:.4f}",
                f"{metrics.calmar_ratio:.4f}",
                f"{metrics.omega_ratio:.4f}",
                f"{metrics.max_drawdown:.4f}",
                f"{metrics.var_95:.4f}",
                f"{metrics.cvar_95:.4f}",
                f"{metrics.win_rate:.4f}",
                f"{metrics.profit_factor:.4f}",
                f"{metrics.kelly_criterion:.4f}",
                f"{metrics.skewness:.4f}",
                f"{metrics.kurtosis:.4f}",
                f"{metrics.hurst_exponent:.4f}"
            ]
        }
        
        # Create table
        fig = go.Figure(data=[go.Table(
            header=dict(values=list(metrics_data.keys()),
                       fill_color='paleturquoise',
                       align='left'),
            cells=dict(values=list(metrics_data.values()),
                      fill_color='lavender',
                      align='left'))
        ])
        
        fig.update_layout(title="Quantitative Metrics Summary")
        
        return fig

# Example usage and testing
def test_quantitative_metrics():
    """Test the quantitative metrics calculator"""
    
    logger.info("Testing quantitative metrics calculator")
    
    # Generate sample data
    np.random.seed(42)
    n = 1000
    returns = pd.Series(np.random.normal(0.001, 0.02, n), 
                       index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Generate benchmark data
    benchmark_returns = pd.Series(np.random.normal(0.0008, 0.015, n),
                                 index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize calculator
    calculator = QuantitativeMetricsCalculator(risk_free_rate=0.02, benchmark_returns=benchmark_returns)
    
    # Calculate metrics
    metrics = calculator.calculate_all_metrics(returns)
    
    # Print key metrics
    print("\n=== QUANTITATIVE METRICS SUMMARY ===")
    print(f"Total Return: {metrics.total_return:.4f}")
    print(f"Annualized Return: {metrics.annualized_return:.4f}")
    print(f"Annualized Volatility: {metrics.annualized_volatility:.4f}")
    print(f"Sharpe Ratio: {metrics.sharpe_ratio:.4f}")
    print(f"Sortino Ratio: {metrics.sortino_ratio:.4f}")
    print(f"Calmar Ratio: {metrics.calmar_ratio:.4f}")
    print(f"Max Drawdown: {metrics.max_drawdown:.4f}")
    print(f"VaR (95%): {metrics.var_95:.4f}")
    print(f"CVaR (95%): {metrics.cvar_95:.4f}")
    print(f"Kelly Criterion: {metrics.kelly_criterion:.4f}")
    print(f"Hurst Exponent: {metrics.hurst_exponent:.4f}")
    print(f"Skewness: {metrics.skewness:.4f}")
    print(f"Kurtosis: {metrics.kurtosis:.4f}")
    
    # Test visualizer
    visualizer = MetricsVisualizer()
    dashboard = visualizer.create_performance_dashboard(metrics, returns)
    summary_table = visualizer.create_metrics_summary_table(metrics)
    
    return metrics, dashboard, summary_table

if __name__ == "__main__":
    test_quantitative_metrics()
