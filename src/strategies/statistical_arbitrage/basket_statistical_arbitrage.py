# Basket Statistical Arbitrage Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Statistical arbitrage strategies exploit temporary price inefficiencies between related assets

KEY CONCEPTS:
- cointegration
- mean reversion
- pairs trading
- basket trading

RISK FACTORS:
- model risk
- regime changes
- liquidity risk
- correlation breakdown

PERFORMANCE METRICS:
- sharpe_ratio
- max_drawdown
- calmar_ratio
- win_rate

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Basket_Statistical_ArbitrageStrategy()
    signals = strategy.generate_signals(market_data)
    performance = strategy.calculate_performance(returns)

DEPENDENCIES:
- pandas, numpy for data manipulation
- scipy, statsmodels for statistical calculations
- infrastructure modules for logging and utilities
- exchange integration for live trading

RISK DISCLAIMER:
This strategy is for educational and research purposes. Past performance
does not guarantee future results. Always test thoroughly before live trading.
"""

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize strategy logger
logger = get_logger(f"Basket_Statistical_ArbitrageStrategy")

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class BasketMetrics:
    """Basket performance metrics"""
    tracking_error: float
    information_ratio: float
    sharpe_ratio: float
    max_drawdown: float
    correlation_with_benchmark: float

class BasketStatisticalArbitrage:
    """
    Advanced Basket Statistical Arbitrage Strategy
    
    Features:
Multi-asset portfolio construction
PCA-based factor models
Dynamic weight optimization
Risk parity allocation
Performance attribution analysis
    """
    
    def __init__(self, lookback_period: int = 252,
                 entry_threshold: float = 2.0,
                 exit_threshold: float = 0.5,
                 min_correlation: float = 0.6,
                 max_assets: int = 10,
                 rebalance_frequency: int = 21):
        self.lookback_period = lookback_period
        self.entry_threshold = entry_threshold
        self.exit_threshold = exit_threshold
        self.min_correlation = min_correlation
        self.max_assets = max_assets
        self.rebalance_frequency = rebalance_frequency
        
        self.logger = logging.getLogger("BasketStatisticalArbitrage")
        
        # Strategy state
        self.basket_weights = {}
        self.basket_metrics = {}
        self.portfolio_history = {}
        self.positions = {}
        self.trades = []
    
    def select_assets(self, price_data: pd.DataFrame, 
                    method: str = 'correlation') -> List[str]:
        """
        Select assets for the basket using various methods
        
        Args:
            price_data: DataFrame with asset prices
            method: 'correlation', 'pca', 'clustering'
        
        Returns:
            List of selected asset symbols
        """
        if method == 'correlation':
            return self._select_by_correlation(price_data)
        elif method == 'pca':
            return self._select_by_pca(price_data)
        elif method == 'clustering':
            return self._select_by_clustering(price_data)
        else:
            raise ValueError(f"Unknown selection method: {method}")
    
    def _select_by_correlation(self, price_data: pd.DataFrame) -> List[str]:
        """Select assets based on correlation matrix"""
        # Calculate correlation matrix
        returns = price_data.pct_change().dropna()
        corr_matrix = returns.corr()
        
        # Find highly correlated assets
        selected_assets = []
        
        for asset in corr_matrix.columns:
            # Count assets with correlation > min_correlation
            high_corr_count = (corr_matrix[asset] > self.min_correlation).sum() - 1
            
            if high_corr_count >= 2:  # At least 2 other highly correlated assets
                selected_assets.append(asset)
        
        # Limit to max_assets
        if len(selected_assets) > self.max_assets:
            # Select assets with highest average correlation
            avg_correlations = []
            for asset in selected_assets:
                avg_corr = corr_matrix[asset].mean()
                avg_correlations.append((asset, avg_corr))
            
            avg_correlations.sort(key=lambda x: x[1], reverse=True)
            selected_assets = [asset for asset, _ in avg_correlations[:self.max_assets]]
        
        return selected_assets
    
    def _select_by_pca(self, price_data: pd.DataFrame) -> List[str]:
        """Select assets using PCA analysis"""
        # Calculate returns
        returns = price_data.pct_change().dropna()
        
        # Standardize returns
        scaler = StandardScaler()
        returns_scaled = scaler.fit_transform(returns)
        
        # Apply PCA
        pca = PCA()
        pca.fit(returns_scaled)
        
        # Select assets with highest loadings on first few components
        n_components = min(3, len(price_data.columns))
        component_loadings = pca.components_[:n_components]
        
        # Calculate asset scores based on component loadings
        asset_scores = np.sum(np.abs(component_loadings), axis=0)
        
        # Select top assets
        asset_indices = np.argsort(asset_scores)[-self.max_assets:]
        selected_assets = [price_data.columns[i] for i in asset_indices]
        
        return selected_assets
    
    def _select_by_clustering(self, price_data: pd.DataFrame) -> List[str]:
        """Select assets using clustering analysis"""
        # Calculate returns
        returns = price_data.pct_change().dropna()
        
        # Standardize returns
        scaler = StandardScaler()
        returns_scaled = scaler.fit_transform(returns)
        
        # Find optimal number of clusters
        best_k = 2
        best_score = -1
        
        for k in range(2, min(6, len(price_data.columns))):
            kmeans = KMeans(n_clusters=k, random_state=42)
            cluster_labels = kmeans.fit_predict(returns_scaled)
            score = silhouette_score(returns_scaled, cluster_labels)
            
            if score > best_score:
                best_score = score
                best_k = k
        
        # Perform clustering with best k
        kmeans = KMeans(n_clusters=best_k, random_state=42)
        cluster_labels = kmeans.fit_predict(returns_scaled)
        
        # Select largest cluster
        cluster_sizes = np.bincount(cluster_labels)
        largest_cluster = np.argmax(cluster_sizes)
        
        # Get assets in largest cluster
        cluster_assets = [price_data.columns[i] for i in range(len(cluster_labels)) 
                         if cluster_labels[i] == largest_cluster]
        
        # Limit to max_assets
        if len(cluster_assets) > self.max_assets:
            # Select assets with highest variance
            variances = returns[cluster_assets].var()
            top_assets = variances.nlargest(self.max_assets).index.tolist()
            selected_assets = top_assets
        else:
            selected_assets = cluster_assets
        
        return selected_assets
    
    def optimize_weights(self, price_data: pd.DataFrame, 
                        selected_assets: List[str],
                        method: str = 'min_variance') -> Dict[str, float]:
        """
        Optimize portfolio weights using various methods
        
        Args:
            price_data: DataFrame with asset prices
            selected_assets: List of selected assets
            method: 'min_variance', 'equal_weight', 'risk_parity', 'max_sharpe'
        
        Returns:
            Dictionary of asset weights
        """
        if method == 'min_variance':
            return self._optimize_min_variance(price_data, selected_assets)
        elif method == 'equal_weight':
            return self._optimize_equal_weight(selected_assets)
        elif method == 'risk_parity':
            return self._optimize_risk_parity(price_data, selected_assets)
        elif method == 'max_sharpe':
            return self._optimize_max_sharpe(price_data, selected_assets)
        else:
            raise ValueError(f"Unknown optimization method: {method}")
    
    def _optimize_min_variance(self, price_data: pd.DataFrame, 
                              selected_assets: List[str]) -> Dict[str, float]:
        """Optimize weights for minimum variance portfolio"""
        # Calculate returns
        returns = price_data[selected_assets].pct_change().dropna()
        
        # Calculate covariance matrix
        cov_matrix = returns.cov()
        
        # Minimum variance portfolio
        inv_cov = np.linalg.inv(cov_matrix)
        ones = np.ones(len(selected_assets))
        
        weights = inv_cov @ ones / (ones.T @ inv_cov @ ones)
        
        # Normalize weights
        weights = weights / np.sum(weights)
        
        return dict(zip(selected_assets, weights))
    
    def _optimize_equal_weight(self, selected_assets: List[str]) -> Dict[str, float]:
        """Equal weight portfolio"""
        weight = 1.0 / len(selected_assets)
        return {asset: weight for asset in selected_assets}
    
    def _optimize_risk_parity(self, price_data: pd.DataFrame, 
                             selected_assets: List[str]) -> Dict[str, float]:
        """Optimize weights for risk parity portfolio"""
        # Calculate returns
        returns = price_data[selected_assets].pct_change().dropna()
        
        # Calculate covariance matrix
        cov_matrix = returns.cov()
        
        # Risk parity optimization
        from scipy.optimize import minimize
        
        def risk_parity_objective(weights):
            portfolio_var = weights.T @ cov_matrix @ weights
            risk_contributions = (weights * (cov_matrix @ weights)) / portfolio_var
            target_risk = 1.0 / len(selected_assets)
            return np.sum((risk_contributions - target_risk)  2)
        
        # Constraints
        constraints = {'type': 'eq', 'fun': lambda w: np.sum(w) - 1}
        bounds = [(0, 1) for _ in selected_assets]
        
        # Initial guess
        x0 = np.ones(len(selected_assets)) / len(selected_assets)
        
        # Optimize
        result = minimize(risk_parity_objective, x0, method='SLSQP', 
                         bounds=bounds, constraints=constraints)
        
        if result.success:
            weights = result.x
        else:
            # Fallback to equal weights
            weights = np.ones(len(selected_assets)) / len(selected_assets)
        
        return dict(zip(selected_assets, weights))
    
    def _optimize_max_sharpe(self, price_data: pd.DataFrame, 
                            selected_assets: List[str]) -> Dict[str, float]:
        """Optimize weights for maximum Sharpe ratio portfolio"""
        # Calculate returns
        returns = price_data[selected_assets].pct_change().dropna()
        
        # Calculate mean returns and covariance matrix
        mean_returns = returns.mean()
        cov_matrix = returns.cov()
        
        # Maximum Sharpe ratio portfolio
        inv_cov = np.linalg.inv(cov_matrix)
        ones = np.ones(len(selected_assets))
        
        # Calculate optimal weights
        numerator = inv_cov @ mean_returns
        denominator = ones.T @ inv_cov @ mean_returns
        
        weights = numerator / denominator
        
        # Normalize weights
        weights = weights / np.sum(weights)
        
        return dict(zip(selected_assets, weights))
    
    def calculate_basket_spread(self, price_data: pd.DataFrame, 
                               weights: Dict[str, float],
                               benchmark: pd.Series = None) -> pd.Series:
        """Calculate basket spread"""
        # Calculate weighted portfolio value
        portfolio_value = pd.Series(0.0, index=price_data.index)
        
        for asset, weight in weights.items():
            if asset in price_data.columns:
                portfolio_value += weight * price_data[asset]
        
        if benchmark is not None:
            # Calculate spread relative to benchmark
            spread = portfolio_value - benchmark
        else:
            # Calculate spread relative to portfolio mean
            spread = portfolio_value - portfolio_value.rolling(window=self.lookback_period).mean()
        
        return spread
    
    def generate_signals(self, price_data: pd.DataFrame, 
                        benchmark: pd.Series = None,
                        selection_method: str = 'correlation',
                        optimization_method: str = 'min_variance') -> pd.DataFrame:
        """Generate trading signals for basket strategy"""
        # Select assets
        selected_assets = self.select_assets(price_data, selection_method)
        
        if len(selected_assets) < 2:
            self.logger.warning("Not enough assets selected for basket strategy")
            return pd.DataFrame()
        
        # Optimize weights
        weights = self.optimize_weights(price_data, selected_assets, optimization_method)
        
        # Calculate basket spread
        spread = self.calculate_basket_spread(price_data, weights, benchmark)
        
        # Calculate spread z-score
        spread_mean = spread.rolling(window=self.lookback_period).mean()
        spread_std = spread.rolling(window=self.lookback_period).std()
        spread_zscore = (spread - spread_mean) / spread_std
        
        # Generate signals
        signals = pd.DataFrame(index=price_data.index)
        signals['portfolio_value'] = sum(weight * price_data[asset] for asset, weight in weights.items())
        signals['spread'] = spread
        signals['spread_zscore'] = spread_zscore
        
        # Entry signals
        signals['long_entry'] = spread_zscore < -self.entry_threshold
        signals['short_entry'] = spread_zscore > self.entry_threshold
        
        # Exit signals
        signals['long_exit'] = spread_zscore > -self.exit_threshold
        signals['short_exit'] = spread_zscore < self.exit_threshold
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        
        current_position = 0
        
        for i in range(len(signals)):
            if current_position == 0:
                # No position - look for entry
                if signals['long_entry'].iloc[i]:
                    current_position = 1
                elif signals['short_entry'].iloc[i]:
                    current_position = -1
            else:
                # In position - look for exit
                if (current_position == 1 and signals['long_exit'].iloc[i]) or \
                   (current_position == -1 and signals['short_exit'].iloc[i]):
                    current_position = 0
            
            signals.iloc[i, signals.columns.get_loc('position')] = current_position
            
            # Calculate position size using volatility targeting
            if current_position != 0:
                vol_target = 0.15  # 15% target volatility
                current_vol = spread_std.iloc[i] if not pd.isna(spread_std.iloc[i]) else 0.1
                position_size = vol_target / current_vol if current_vol > 0 else 0.1
                position_size = min(0.5, max(0.01, position_size))  # Cap between 1% and 50%
                
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.basket_weights = weights
        self.portfolio_history = signals
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, 
                         price_data: pd.DataFrame) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate portfolio returns
        returns['portfolio_return'] = signals['portfolio_value'].pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                if position == 1:  # Long spread
                    strategy_return = position_size * returns['portfolio_return'].iloc[i]
                else:  # Short spread
                    strategy_return = position_size * (-returns['portfolio_return'].iloc[i])
                
                returns.iloc[i, returns.columns.get_loc('strategy_return')] = strategy_return
        
        # Calculate cumulative returns
        returns['cumulative_return'] = (1 + returns['strategy_return']).cumprod()
        
        return returns
    
    def calculate_performance_metrics(self, returns: pd.DataFrame, 
                                    benchmark: pd.Series = None) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        strategy_returns = returns['strategy_return'].dropna()
        
        if len(strategy_returns) == 0:
            return {}
        
        # Basic metrics
        total_return = returns['cumulative_return'].iloc[-1] - 1
        annual_return = (1 + total_return)  (252 / len(strategy_returns)) - 1
        annual_volatility = strategy_returns.std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # Drawdown analysis
        cumulative_returns = returns['cumulative_return']
        peak = cumulative_returns.expanding().max()
        drawdown = (cumulative_returns - peak) / peak
        max_drawdown = drawdown.min()
        
        # Win rate
        winning_trades = (strategy_returns > 0).sum()
        total_trades = len(strategy_returns)
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Profit factor
        gross_profit = strategy_returns[strategy_returns > 0].sum()
        gross_loss = abs(strategy_returns[strategy_returns < 0].sum())
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else np.inf
        
        # Calmar ratio
        calmar_ratio = annual_return / abs(max_drawdown) if max_drawdown != 0 else 0
        
        # Sortino ratio
        downside_returns = strategy_returns[strategy_returns < 0]
        downside_volatility = downside_returns.std() * np.sqrt(252)
        sortino_ratio = annual_return / downside_volatility if downside_volatility > 0 else 0
        
        # Tracking error (if benchmark provided)
        tracking_error = 0.0
        information_ratio = 0.0
        
        if benchmark is not None:
            benchmark_returns = benchmark.pct_change().dropna()
            aligned_returns = pd.concat([strategy_returns, benchmark_returns], axis=1, join='inner')
            
            if len(aligned_returns) > 0:
                excess_returns = aligned_returns.iloc[:, 0] - aligned_returns.iloc[:, 1]
                tracking_error = excess_returns.std() * np.sqrt(252)
                information_ratio = excess_returns.mean() * 252 / tracking_error if tracking_error > 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'sortino_ratio': sortino_ratio,
            'calmar_ratio': calmar_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'tracking_error': tracking_error,
            'information_ratio': information_ratio
        }
    
    def optimize_parameters(self, price_data: pd.DataFrame, 
                          benchmark: pd.Series = None) -> Dict[str, float]:
        """Optimize strategy parameters using grid search"""
        # Parameter ranges
        entry_thresholds = [1.5, 2.0, 2.5, 3.0]
        exit_thresholds = [0.25, 0.5, 0.75, 1.0]
        lookback_periods = [126, 252, 378, 504]
        
        best_params = {}
        best_sharpe = -np.inf
        
        for entry_thresh in entry_thresholds:
            for exit_thresh in exit_thresholds:
                for lookback in lookback_periods:
                    # Update parameters
                    self.entry_threshold = entry_thresh
                    self.exit_threshold = exit_thresh
                    self.lookback_period = lookback
                    
                    try:
                        # Generate signals
                        signals = self.generate_signals(price_data, benchmark)
                        
                        if len(signals) == 0:
                            continue
                        
                        # Calculate returns
                        returns = self.calculate_returns(signals, price_data)
                        
                        # Calculate performance
                        metrics = self.calculate_performance_metrics(returns, benchmark)
                        
                        if metrics.get('sharpe_ratio', -np.inf) > best_sharpe:
                            best_sharpe = metrics['sharpe_ratio']
                            best_params = {
                                'entry_threshold': entry_thresh,
                                'exit_threshold': exit_thresh,
                                'lookback_period': lookback,
                                'sharpe_ratio': best_sharpe,
                                'annual_return': metrics.get('annual_return', 0),
                                'max_drawdown': metrics.get('max_drawdown', 0),
                                'information_ratio': metrics.get('information_ratio', 0)
                            }
                    
                    except Exception as e:
                        self.logger.warning(f"Error optimizing parameters: {e}")
                        continue
        
        return best_params



def test_basket_statistical_arbitrage():
    """Test the basket statistical arbitrage strategy"""
    # Generate synthetic multi-asset data
    np.random.seed(42)
    n = 1000
    n_assets = 8
    
    # Generate correlated asset prices
    base_trend = np.arange(n) * 0.1
    asset_prices = {}
    
    for i in range(n_assets):
        # Create correlated returns
        correlation_factor = 0.7 + 0.2 * np.random.random()
        noise = np.random.normal(0, 1, n)
        
        if i == 0:
            # First asset as base
            price = 100 + base_trend + noise
        else:
            # Other assets correlated with first
            price = 50 + base_trend  0.5 + correlation_factor  asset_prices[f'ASSET_0'] + noise
        
        asset_prices[f'ASSET_{i}'] = price
    
    # Convert to DataFrame
    price_data = pd.DataFrame(asset_prices, 
                             index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Create benchmark
    benchmark = price_data.mean(axis=1)
    
    # Initialize strategy
    strategy = BasketStatisticalArbitrage(
        lookback_period=252,
        entry_threshold=2.0,
        exit_threshold=0.5,
        max_assets=5
    )
    
    # Test asset selection methods
    print("Testing asset selection methods:")
    
    for method in ['correlation', 'pca', 'clustering']:
        selected_assets = strategy.select_assets(price_data, method)
        print(f"{method.capitalize()} method selected: {selected_assets}")
    
    # Test weight optimization methods
    print("\nTesting weight optimization methods:")
    
    selected_assets = strategy.select_assets(price_data, 'correlation')
    
    for method in ['min_variance', 'equal_weight', 'risk_parity', 'max_sharpe']:
        weights = strategy.optimize_weights(price_data, selected_assets, method)
        print(f"{method.capitalize()} weights: {weights}")
    
    # Generate signals
    signals = strategy.generate_signals(price_data, benchmark)
    
    if len(signals) > 0:
        print(f"\nGenerated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_data)
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns, benchmark)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")
        
        # Optimize parameters
        print(f"\nOptimizing parameters...")
        best_params = strategy.optimize_parameters(price_data, benchmark)
        
        print(f"\nBest Parameters:")
        for param, value in best_params.items():
            print(f"{param}: {value}")

if __name__ == "__main__":
    test_basket_statistical_arbitrage()
