# Visualization and Documentation Components

## Advanced Charting and Analysis Tools

```python
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

class TradingVisualization:
    """
    Advanced Trading Visualization Tools
    
    Features:
    - Interactive charts with Plotly
    - Performance analytics
    - Risk visualization
    - Strategy comparison
    - Real-time monitoring
    """
    
    def __init__(self, theme: str = 'plotly_white'):
        self.theme = theme
        plt.style.use('seaborn-v0_8')
        sns.set_palette("husl")
    
    def plot_price_and_signals(self, data: pd.DataFrame, signals: pd.DataFrame, 
                             title: str = "Price and Trading Signals"):
        """Plot price data with trading signals"""
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=('Price and Signals', 'Volume'),
            row_width=[0.7, 0.3]
        )
        
        # Plot price
        fig.add_trace(
            go.Scatter(x=data.index, y=data['close'], name='Price', line=dict(color='blue')),
            row=1, col=1
        )
        
        # Plot buy signals
        buy_signals = signals[signals['position'] == 1]
        if len(buy_signals) > 0:
            fig.add_trace(
                go.Scatter(x=buy_signals.index, y=buy_signals['price'], 
                          mode='markers', marker=dict(color='green', size=10),
                          name='Buy Signal'),
                row=1, col=1
            )
        
        # Plot sell signals
        sell_signals = signals[signals['position'] == -1]
        if len(sell_signals) > 0:
            fig.add_trace(
                go.Scatter(x=sell_signals.index, y=sell_signals['price'], 
                          mode='markers', marker=dict(color='red', size=10),
                          name='Sell Signal'),
                row=1, col=1
            )
        
        # Plot volume
        fig.add_trace(
            go.Bar(x=data.index, y=data['volume'], name='Volume', opacity=0.7),
            row=2, col=1
        )
        
        fig.update_layout(
            title=title,
            xaxis_title='Date',
            yaxis_title='Price',
            template=self.theme,
            height=600
        )
        
        return fig
    
    def plot_performance_metrics(self, returns: pd.DataFrame, title: str = "Performance Metrics"):
        """Plot comprehensive performance metrics"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Cumulative Returns', 'Drawdown', 'Rolling Sharpe', 'Monthly Returns'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Cumulative returns
        fig.add_trace(
            go.Scatter(x=returns.index, y=returns['cumulative_return'], 
                      name='Cumulative Returns', line=dict(color='blue')),
            row=1, col=1
        )
        
        # Drawdown
        peak = returns['cumulative_return'].expanding().max()
        drawdown = (returns['cumulative_return'] - peak) / peak
        
        fig.add_trace(
            go.Scatter(x=returns.index, y=drawdown, 
                      name='Drawdown', line=dict(color='red'), fill='tonexty'),
            row=1, col=2
        )
        
        # Rolling Sharpe ratio
        rolling_sharpe = returns['strategy_return'].rolling(window=252).mean() / returns['strategy_return'].rolling(window=252).std() * np.sqrt(252)
        
        fig.add_trace(
            go.Scatter(x=returns.index, y=rolling_sharpe, 
                      name='Rolling Sharpe', line=dict(color='green')),
            row=2, col=1
        )
        
        # Monthly returns
        monthly_returns = returns['strategy_return'].resample('M').sum()
        
        fig.add_trace(
            go.Bar(x=monthly_returns.index, y=monthly_returns.values, 
                   name='Monthly Returns', marker_color=['green' if x > 0 else 'red' for x in monthly_returns.values]),
            row=2, col=2
        )
        
        fig.update_layout(
            title=title,
            template=self.theme,
            height=800
        )
        
        return fig
    
    def plot_risk_metrics(self, returns: pd.DataFrame, title: str = "Risk Metrics"):
        """Plot risk analysis metrics"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Returns Distribution', 'VaR Analysis', 'Correlation Matrix', 'Risk-Return Scatter'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Returns distribution
        fig.add_trace(
            go.Histogram(x=returns['strategy_return'], name='Returns Distribution', nbinsx=50),
            row=1, col=1
        )
        
        # VaR analysis
        returns_sorted = returns['strategy_return'].sort_values()
        var_95 = returns_sorted.quantile(0.05)
        var_99 = returns_sorted.quantile(0.01)
        
        fig.add_trace(
            go.Scatter(x=returns_sorted.index, y=returns_sorted.values, 
                      name='Returns', line=dict(color='blue')),
            row=1, col=2
        )
        
        fig.add_hline(y=var_95, line_dash="dash", line_color="red", 
                     annotation_text=f"VaR 95%: {var_95:.4f}", row=1, col=2)
        fig.add_hline(y=var_99, line_dash="dash", line_color="orange", 
                     annotation_text=f"VaR 99%: {var_99:.4f}", row=1, col=2)
        
        # Correlation matrix (if multiple assets)
        if len(returns.columns) > 2:
            corr_matrix = returns.corr()
            fig.add_trace(
                go.Heatmap(z=corr_matrix.values, x=corr_matrix.columns, y=corr_matrix.index,
                          colorscale='RdBu', zmid=0),
                row=2, col=1
            )
        
        # Risk-return scatter
        if len(returns.columns) > 2:
            annual_returns = returns.mean() * 252
            annual_volatility = returns.std() * np.sqrt(252)
            
            fig.add_trace(
                go.Scatter(x=annual_volatility, y=annual_returns, 
                          mode='markers+text', text=annual_returns.index,
                          name='Risk-Return', marker=dict(size=10)),
                row=2, col=2
            )
        
        fig.update_layout(
            title=title,
            template=self.theme,
            height=800
        )
        
        return fig
    
    def plot_strategy_comparison(self, strategies: Dict[str, pd.DataFrame], 
                               title: str = "Strategy Comparison"):
        """Plot comparison of multiple strategies"""
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Cumulative Returns', 'Drawdown Comparison', 'Rolling Sharpe', 'Performance Metrics'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        colors = px.colors.qualitative.Set1
        
        # Plot cumulative returns for each strategy
        for i, (name, returns) in enumerate(strategies.items()):
            fig.add_trace(
                go.Scatter(x=returns.index, y=returns['cumulative_return'], 
                          name=name, line=dict(color=colors[i % len(colors)])),
                row=1, col=1
            )
        
        # Plot drawdown comparison
        for i, (name, returns) in enumerate(strategies.items()):
            peak = returns['cumulative_return'].expanding().max()
            drawdown = (returns['cumulative_return'] - peak) / peak
            
            fig.add_trace(
                go.Scatter(x=returns.index, y=drawdown, 
                          name=f'{name} Drawdown', line=dict(color=colors[i % len(colors)])),
                row=1, col=2
            )
        
        # Plot rolling Sharpe comparison
        for i, (name, returns) in enumerate(strategies.items()):
            rolling_sharpe = returns['strategy_return'].rolling(window=252).mean() / returns['strategy_return'].rolling(window=252).std() * np.sqrt(252)
            
            fig.add_trace(
                go.Scatter(x=returns.index, y=rolling_sharpe, 
                          name=f'{name} Sharpe', line=dict(color=colors[i % len(colors)])),
                row=2, col=1
            )
        
        # Performance metrics table
        metrics_data = []
        for name, returns in strategies.items():
            total_return = returns['cumulative_return'].iloc[-1] - 1
            annual_return = (1 + total_return) ** (252 / len(returns)) - 1
            annual_volatility = returns['strategy_return'].std() * np.sqrt(252)
            sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
            
            peak = returns['cumulative_return'].expanding().max()
            drawdown = (returns['cumulative_return'] - peak) / peak
            max_drawdown = drawdown.min()
            
            metrics_data.append({
                'Strategy': name,
                'Total Return': f"{total_return:.2%}",
                'Annual Return': f"{annual_return:.2%}",
                'Volatility': f"{annual_volatility:.2%}",
                'Sharpe Ratio': f"{sharpe_ratio:.2f}",
                'Max Drawdown': f"{max_drawdown:.2%}"
            })
        
        metrics_df = pd.DataFrame(metrics_data)
        
        fig.add_trace(
            go.Table(
                header=dict(values=list(metrics_df.columns), fill_color='lightblue'),
                cells=dict(values=[metrics_df[col] for col in metrics_df.columns], 
                          fill_color='white')
            ),
            row=2, col=2
        )
        
        fig.update_layout(
            title=title,
            template=self.theme,
            height=800
        )
        
        return fig
    
    def plot_real_time_monitoring(self, data: pd.DataFrame, signals: pd.DataFrame, 
                                 title: str = "Real-Time Monitoring"):
        """Plot real-time monitoring dashboard"""
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Price & Signals', 'P&L', 'Position Size', 'Risk Metrics', 'Volume Profile', 'Market Depth'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Price and signals
        fig.add_trace(
            go.Scatter(x=data.index, y=data['close'], name='Price', line=dict(color='blue')),
            row=1, col=1
        )
        
        # P&L
        if 'pnl' in signals.columns:
            fig.add_trace(
                go.Scatter(x=signals.index, y=signals['pnl'], name='P&L', line=dict(color='green')),
                row=1, col=2
            )
        
        # Position size
        if 'position_size' in signals.columns:
            fig.add_trace(
                go.Scatter(x=signals.index, y=signals['position_size'], name='Position Size', line=dict(color='orange')),
                row=2, col=1
            )
        
        # Risk metrics
        if 'volatility' in signals.columns:
            fig.add_trace(
                go.Scatter(x=signals.index, y=signals['volatility'], name='Volatility', line=dict(color='red')),
                row=2, col=2
            )
        
        # Volume profile
        fig.add_trace(
            go.Bar(x=data.index, y=data['volume'], name='Volume', opacity=0.7),
            row=3, col=1
        )
        
        # Market depth (simulated)
        if 'bid_price' in signals.columns and 'ask_price' in signals.columns:
            fig.add_trace(
                go.Scatter(x=signals.index, y=signals['bid_price'], name='Bid', line=dict(color='green')),
                row=3, col=2
            )
            fig.add_trace(
                go.Scatter(x=signals.index, y=signals['ask_price'], name='Ask', line=dict(color='red')),
                row=3, col=2
            )
        
        fig.update_layout(
            title=title,
            template=self.theme,
            height=1000
        )
        
        return fig

class PerformanceAnalytics:
    """
    Advanced Performance Analytics
    
    Features:
    - Risk-adjusted returns
    - Factor analysis
    - Regime analysis
    - Stress testing
    - Attribution analysis
    """
    
    def __init__(self):
        self.logger = logging.getLogger("PerformanceAnalytics")
    
    def calculate_risk_metrics(self, returns: pd.Series) -> Dict[str, float]:
        """Calculate comprehensive risk metrics"""
        # Basic metrics
        total_return = (1 + returns).prod() - 1
        annual_return = (1 + total_return) ** (252 / len(returns)) - 1
        annual_volatility = returns.std() * np.sqrt(252)
        
        # Risk-adjusted metrics
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # Sortino ratio
        downside_returns = returns[returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252)
        sortino_ratio = annual_return / downside_volatility if downside_volatility > 0 else 0
        
        # Calmar ratio
        cumulative_returns = (1 + returns).cumprod()
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()
        calmar_ratio = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # VaR and CVaR
        var_95 = returns.quantile(0.05)
        var_99 = returns.quantile(0.01)
        cvar_95 = returns[returns <= var_95].mean()
        cvar_99 = returns[returns <= var_99].mean()
        
        # Skewness and Kurtosis
        skewness = returns.skew()
        kurtosis = returns.kurtosis()
        
        # Tail ratio
        tail_ratio = returns.quantile(0.95) / abs(returns.quantile(0.05)) if returns.quantile(0.05) != 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_drawdown,
            'var_95': var_95,
            'var_99': var_99,
            'cvar_95': cvar_95,
            'cvar_99': cvar_99,
            'skewness': skewness,
            'kurtosis': kurtosis,
            'tail_ratio': tail_ratio
        }
    
    def factor_analysis(self, returns: pd.Series, factors: pd.DataFrame) -> Dict[str, float]:
        """Perform factor analysis"""
        from sklearn.linear_model import LinearRegression
        
        # Align data
        aligned_data = pd.concat([returns, factors], axis=1, join='inner')
        aligned_data = aligned_data.dropna()
        
        if len(aligned_data) < 10:
            return {}
        
        # Fit factor model
        X = aligned_data.iloc[:, 1:]  # Factors
        y = aligned_data.iloc[:, 0]   # Returns
        
        model = LinearRegression()
        model.fit(X, y)
        
        # Calculate metrics
        r_squared = model.score(X, y)
        factor_loadings = dict(zip(factors.columns, model.coef_))
        alpha = model.intercept_
        
        return {
            'r_squared': r_squared,
            'alpha': alpha,
            'factor_loadings': factor_loadings
        }
    
    def regime_analysis(self, returns: pd.Series, n_regimes: int = 2) -> Dict[str, any]:
        """Perform regime analysis using Hidden Markov Model"""
        from hmmlearn import hmm
        
        # Prepare data
        returns_array = returns.dropna().values.reshape(-1, 1)
        
        if len(returns_array) < 100:
            return {}
        
        # Fit HMM
        model = hmm.GaussianHMM(n_components=n_regimes, covariance_type="full")
        model.fit(returns_array)
        
        # Get regime states
        states = model.predict(returns_array)
        
        # Calculate regime statistics
        regime_stats = {}
        for i in range(n_regimes):
            regime_returns = returns_array[states == i]
            regime_stats[f'regime_{i}'] = {
                'mean': regime_returns.mean(),
                'std': regime_returns.std(),
                'frequency': len(regime_returns) / len(returns_array)
            }
        
        return {
            'regime_states': states,
            'regime_stats': regime_stats,
            'transition_matrix': model.transmat_
        }
    
    def stress_test(self, returns: pd.Series, stress_scenarios: Dict[str, float]) -> Dict[str, float]:
        """Perform stress testing"""
        stress_results = {}
        
        for scenario_name, stress_factor in stress_scenarios.items():
            # Apply stress factor to returns
            stressed_returns = returns * stress_factor
            
            # Calculate stressed metrics
            stressed_total_return = (1 + stressed_returns).prod() - 1
            stressed_volatility = stressed_returns.std() * np.sqrt(252)
            stressed_max_drawdown = self._calculate_max_drawdown(stressed_returns)
            
            stress_results[scenario_name] = {
                'total_return': stressed_total_return,
                'volatility': stressed_volatility,
                'max_drawdown': stressed_max_drawdown
            }
        
        return stress_results
    
    def _calculate_max_drawdown(self, returns: pd.Series) -> float:
        """Calculate maximum drawdown"""
        cumulative_returns = (1 + returns).cumprod()
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        return drawdown.min()

# Example Usage and Testing

def test_visualization_tools():
    """Test the visualization tools"""
    # Generate synthetic data
    np.random.seed(42)
    n = 1000
    
    # Generate price data
    returns = np.random.normal(0, 0.02, n)
    prices = 100 * np.cumprod(1 + returns)
    
    # Create DataFrame
    data = pd.DataFrame({
        'open': prices,
        'high': prices * 1.01,
        'low': prices * 0.99,
        'close': prices,
        'volume': np.random.randint(1000, 10000, n)
    }, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Generate signals
    signals = pd.DataFrame(index=data.index)
    signals['price'] = data['close']
    signals['position'] = np.random.choice([-1, 0, 1], n, p=[0.1, 0.8, 0.1])
    signals['strategy_return'] = np.random.normal(0, 0.01, n)
    signals['cumulative_return'] = (1 + signals['strategy_return']).cumprod()
    
    # Initialize visualization tools
    viz = TradingVisualization()
    
    # Test plotting functions
    print("Testing visualization tools...")
    
    # Plot price and signals
    fig1 = viz.plot_price_and_signals(data, signals)
    print("✓ Price and signals plot created")
    
    # Plot performance metrics
    fig2 = viz.plot_performance_metrics(signals)
    print("✓ Performance metrics plot created")
    
    # Plot risk metrics
    fig3 = viz.plot_risk_metrics(signals)
    print("✓ Risk metrics plot created")
    
    # Test performance analytics
    analytics = PerformanceAnalytics()
    
    # Calculate risk metrics
    risk_metrics = analytics.calculate_risk_metrics(signals['strategy_return'])
    print("✓ Risk metrics calculated")
    
    print(f"\nRisk Metrics Summary:")
    for metric, value in risk_metrics.items():
        if isinstance(value, float):
            print(f"{metric}: {value:.4f}")
        else:
            print(f"{metric}: {value}")

if __name__ == "__main__":
    test_visualization_tools()
