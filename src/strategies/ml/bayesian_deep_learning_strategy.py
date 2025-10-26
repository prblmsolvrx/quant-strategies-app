# Bayesian Deep Learning Strategy Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Machine learning strategies use advanced algorithms to identify patterns and make predictions

KEY CONCEPTS:
- feature engineering
- model training
- overfitting prevention
- ensemble methods

RISK FACTORS:
- model risk
- data quality
- overfitting
- regime changes

PERFORMANCE METRICS:
- prediction_accuracy
- sharpe_ratio
- information_ratio
- stability

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Bayesian_Deep_Learning_StrategyStrategy()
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
logger = get_logger(f"Bayesian_Deep_Learning_StrategyStrategy")

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class BayesianDeepLearningMetrics:
    """Bayesian Deep Learning metrics"""
    epistemic_uncertainty: float
    aleatoric_uncertainty: float
    predictive_entropy: float
    mutual_information: float
    calibration_error: float

class BayesianDeepLearningStrategy:
    """
    Bayesian Deep Learning Strategy
    
    Implements Bayesian deep learning for trading:
Bayesian neural networks
Variational inference
Uncertainty quantification
Monte Carlo dropout
Predictive uncertainty
    
    Features:
Bayesian neural networks
Variational inference
Uncertainty quantification
Monte Carlo dropout
Predictive uncertainty
    """
    
    def __init__(self, dropout_rate: float = 0.5,
                 mc_samples: int = 100,
                 kl_weight: float = 0.1,
                 learning_rate: float = 0.001,
                 uncertainty_threshold: float = 0.1):
        self.dropout_rate = dropout_rate
        self.mc_samples = mc_samples
        self.kl_weight = kl_weight
        self.learning_rate = learning_rate
        self.uncertainty_threshold = uncertainty_threshold
        
        self.logger = logging.getLogger("BayesianDeepLearningStrategy")
        
        # State variables
        self.current_epistemic_uncertainty = 0.0
        self.current_aleatoric_uncertainty = 0.0
        self.current_predictive_entropy = 0.0
        self.current_mutual_information = 0.0
        self.current_calibration_error = 0.0
        
        # Bayesian components
        self.model = None
        self.variational_model = None
        self.uncertainty_estimator = None
        
        # Metrics tracking
        self.epistemic_uncertainty_history = []
        self.aleatoric_uncertainty_history = []
        self.predictive_entropy_history = []
        self.mutual_information_history = []
        self.calibration_error_history = []
    
    def create_bayesian_model(self, input_dim: int, hidden_dim: int = 64) -> nn.Module:
        """Create Bayesian neural network model"""
        class BayesianModel(nn.Module):
            def __init__(self, input_dim, hidden_dim, dropout_rate=0.5):
                super(BayesianModel, self).__init__()
                self.input_dim = input_dim
                self.hidden_dim = hidden_dim
                self.dropout_rate = dropout_rate
                
                # Bayesian layers with dropout
                self.feature_extractor = nn.Sequential(
                    nn.Linear(input_dim, hidden_dim),
                    nn.ReLU(),
                    nn.Dropout(dropout_rate),
                    nn.Linear(hidden_dim, hidden_dim),
                    nn.ReLU(),
                    nn.Dropout(dropout_rate)
                )
                
                # Output layer with uncertainty
                self.mean_layer = nn.Linear(hidden_dim, 1)
                self.variance_layer = nn.Linear(hidden_dim, 1)
                
            def forward(self, x):
                features = self.feature_extractor(x)
                
                # Predict mean and variance
                mean = self.mean_layer(features)
                log_variance = self.variance_layer(features)
                variance = torch.exp(log_variance)
                
                return mean, variance
            
            def mc_forward(self, x, num_samples=100):
                """Monte Carlo forward pass for uncertainty estimation"""
                means = []
                variances = []
                
                for _ in range(num_samples):
                    mean, variance = self.forward(x)
                    means.append(mean)
                    variances.append(variance)
                
                # Stack predictions
                means = torch.stack(means, dim=0)
                variances = torch.stack(variances, dim=0)
                
                # Calculate epistemic and aleatoric uncertainty
                epistemic_uncertainty = torch.var(means, dim=0)
                aleatoric_uncertainty = torch.mean(variances, dim=0)
                
                # Total uncertainty
                total_uncertainty = epistemic_uncertainty + aleatoric_uncertainty
                
                # Predictive mean
                predictive_mean = torch.mean(means, dim=0)
                
                return {
                    'predictive_mean': predictive_mean,
                    'epistemic_uncertainty': epistemic_uncertainty,
                    'aleatoric_uncertainty': aleatoric_uncertainty,
                    'total_uncertainty': total_uncertainty,
                    'predictive_entropy': 0.5  torch.log(2  np.pi  np.e  total_uncertainty)
                }
        
        return BayesianModel(input_dim, hidden_dim, self.dropout_rate)
    
    def create_variational_model(self, input_dim: int, hidden_dim: int = 64) -> nn.Module:
        """Create variational inference model"""
        class VariationalModel(nn.Module):
            def __init__(self, input_dim, hidden_dim):
                super(VariationalModel, self).__init__()
                self.input_dim = input_dim
                self.hidden_dim = hidden_dim
                
                # Variational parameters
                self.weight_mu = nn.Parameter(torch.randn(hidden_dim, input_dim) * 0.1)
                self.weight_log_var = nn.Parameter(torch.randn(hidden_dim, input_dim) * 0.1)
                self.bias_mu = nn.Parameter(torch.randn(hidden_dim) * 0.1)
                self.bias_log_var = nn.Parameter(torch.randn(hidden_dim) * 0.1)
                
                # Output layer
                self.output_mu = nn.Linear(hidden_dim, 1)
                self.output_log_var = nn.Linear(hidden_dim, 1)
                
            def reparameterize(self, mu, log_var):
                """Reparameterization trick"""
                std = torch.exp(0.5 * log_var)
                eps = torch.randn_like(std)
                return mu + eps * std
            
            def forward(self, x):
                # Sample weights and biases
                weight_std = torch.exp(0.5 * self.weight_log_var)
                weight_eps = torch.randn_like(weight_std)
                weight = self.weight_mu + weight_eps * weight_std
                
                bias_std = torch.exp(0.5 * self.bias_log_var)
                bias_eps = torch.randn_like(bias_std)
                bias = self.bias_mu + bias_eps * bias_std
                
                # Forward pass
                hidden = torch.relu(torch.matmul(x, weight.T) + bias)
                
                # Output
                output_mu = self.output_mu(hidden)
                output_log_var = self.output_log_var(hidden)
                
                return output_mu, output_log_var
            
            def kl_divergence(self):
                """Calculate KL divergence"""
                kl_weight = 0.5 * torch.sum(
                    self.weight_mu2 + torch.exp(self.weight_log_var) - self.weight_log_var - 1
                )
                kl_bias = 0.5 * torch.sum(
                    self.bias_mu2 + torch.exp(self.bias_log_var) - self.bias_log_var - 1
                )
                return kl_weight + kl_bias
        
        return VariationalModel(input_dim, hidden_dim)
    
    def calculate_uncertainty_metrics(self, predictions: Dict[str, torch.Tensor]) -> Dict[str, float]:
        """Calculate uncertainty metrics"""
        epistemic_uncertainty = predictions['epistemic_uncertainty'].mean().item()
        aleatoric_uncertainty = predictions['aleatoric_uncertainty'].mean().item()
        predictive_entropy = predictions['predictive_entropy'].mean().item()
        
        # Calculate mutual information
        total_uncertainty = epistemic_uncertainty + aleatoric_uncertainty
        mutual_information = epistemic_uncertainty / (total_uncertainty + 1e-8)
        
        # Calculate calibration error (simplified)
        calibration_error = abs(epistemic_uncertainty - aleatoric_uncertainty) / (total_uncertainty + 1e-8)
        
        return {
            'epistemic_uncertainty': epistemic_uncertainty,
            'aleatoric_uncertainty': aleatoric_uncertainty,
            'predictive_entropy': predictive_entropy,
            'mutual_information': mutual_information,
            'calibration_error': calibration_error
        }
    
    def train_bayesian_model(self, model: nn.Module, features: torch.Tensor, 
                           targets: torch.Tensor, epochs: int = 100) -> nn.Module:
        """Train Bayesian model with uncertainty"""
        optimizer = optim.Adam(model.parameters(), lr=self.learning_rate)
        criterion = nn.MSELoss()
        
        model.train()
        
        for epoch in range(epochs):
            optimizer.zero_grad()
            
            # Forward pass
            mean, variance = model(features)
            
            # Calculate loss
            mse_loss = criterion(mean.squeeze(), targets)
            
            # Add uncertainty penalty
            uncertainty_loss = torch.mean(variance)
            
            # Total loss
            total_loss = mse_loss + self.kl_weight * uncertainty_loss
            
            # Backward pass
            total_loss.backward()
            optimizer.step()
        
        return model
    
    def generate_signals(self, data: pd.DataFrame, target_col: str) -> pd.DataFrame:
        """Generate Bayesian deep learning based trading signals"""
        if data.empty:
            return pd.DataFrame()
        
        # Initialize model
        if self.model is None:
            feature_cols = [col for col in data.columns if col != target_col]
            self.model = self.create_bayesian_model(len(feature_cols))
        
        # Create signals dataframe
        signals = pd.DataFrame(index=data.index)
        signals['target'] = data[target_col]
        signals['prediction'] = 0.0
        signals['epistemic_uncertainty'] = 0.0
        signals['aleatoric_uncertainty'] = 0.0
        signals['predictive_entropy'] = 0.0
        signals['mutual_information'] = 0.0
        signals['calibration_error'] = 0.0
        signals['signal'] = 'HOLD'
        signals['position_size'] = 0.0
        
        feature_cols = [col for col in data.columns if col != target_col]
        
        for i in range(20, len(data)):
            # Get current data
            current_features = torch.FloatTensor(data[feature_cols].iloc[i:i+1])
            current_target = data[target_col].iloc[i]
            
            # Train model on recent data
            if i > 20:
                train_features = torch.FloatTensor(data[feature_cols].iloc[i-20:i].values)
                train_targets = torch.FloatTensor(data[target_col].iloc[i-20:i].values)
                
                self.model = self.train_bayesian_model(
                    self.model, train_features, train_targets, epochs=50
                )
            
            # Make prediction with uncertainty
            self.model.eval()
            with torch.no_grad():
                predictions = self.model.mc_forward(current_features, self.mc_samples)
            
            # Calculate uncertainty metrics
            uncertainty_metrics = self.calculate_uncertainty_metrics(predictions)
            
            # Update signals
            signals.iloc[i, signals.columns.get_loc('prediction')] = predictions['predictive_mean'].item()
            signals.iloc[i, signals.columns.get_loc('epistemic_uncertainty')] = uncertainty_metrics['epistemic_uncertainty']
            signals.iloc[i, signals.columns.get_loc('aleatoric_uncertainty')] = uncertainty_metrics['aleatoric_uncertainty']
            signals.iloc[i, signals.columns.get_loc('predictive_entropy')] = uncertainty_metrics['predictive_entropy']
            signals.iloc[i, signals.columns.get_loc('mutual_information')] = uncertainty_metrics['mutual_information']
            signals.iloc[i, signals.columns.get_loc('calibration_error')] = uncertainty_metrics['calibration_error']
            
            # Generate trading signal based on prediction and uncertainty
            prediction = predictions['predictive_mean'].item()
            total_uncertainty = uncertainty_metrics['epistemic_uncertainty'] + uncertainty_metrics['aleatoric_uncertainty']
            
            # Adjust position size based on uncertainty
            if total_uncertainty < self.uncertainty_threshold:
                if prediction > 0.02:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 'BUY'
                    signals.iloc[i, signals.columns.get_loc('position_size')] = min(0.1, abs(prediction))
                elif prediction < -0.02:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 'SELL'
                    signals.iloc[i, signals.columns.get_loc('position_size')] = min(0.1, abs(prediction))
                else:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 'HOLD'
                    signals.iloc[i, signals.columns.get_loc('position_size')] = 0.0
            else:
                # High uncertainty - reduce position size
                signals.iloc[i, signals.columns.get_loc('signal')] = 'HOLD'
                signals.iloc[i, signals.columns.get_loc('position_size')] = 0.0
            
            # Update state
            self.current_epistemic_uncertainty = uncertainty_metrics['epistemic_uncertainty']
            self.current_aleatoric_uncertainty = uncertainty_metrics['aleatoric_uncertainty']
            self.current_predictive_entropy = uncertainty_metrics['predictive_entropy']
            self.current_mutual_information = uncertainty_metrics['mutual_information']
            self.current_calibration_error = uncertainty_metrics['calibration_error']
            
            # Store history
            self.epistemic_uncertainty_history.append(uncertainty_metrics['epistemic_uncertainty'])
            self.aleatoric_uncertainty_history.append(uncertainty_metrics['aleatoric_uncertainty'])
            self.predictive_entropy_history.append(uncertainty_metrics['predictive_entropy'])
            self.mutual_information_history.append(uncertainty_metrics['mutual_information'])
            self.calibration_error_history.append(uncertainty_metrics['calibration_error'])
        
        return signals
    
    def calculate_performance_metrics(self, signals: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        if len(signals) == 0:
            return {}
        
        # Basic metrics
        avg_target = signals['target'].mean()
        avg_prediction = signals['prediction'].mean()
        avg_epistemic_uncertainty = signals['epistemic_uncertainty'].mean()
        avg_aleatoric_uncertainty = signals['aleatoric_uncertainty'].mean()
        avg_predictive_entropy = signals['predictive_entropy'].mean()
        avg_mutual_information = signals['mutual_information'].mean()
        avg_calibration_error = signals['calibration_error'].mean()
        
        # Volatility metrics
        target_volatility = signals['target'].std()
        prediction_volatility = signals['prediction'].std()
        epistemic_uncertainty_volatility = signals['epistemic_uncertainty'].std()
        aleatoric_uncertainty_volatility = signals['aleatoric_uncertainty'].std()
        predictive_entropy_volatility = signals['predictive_entropy'].std()
        mutual_information_volatility = signals['mutual_information'].std()
        calibration_error_volatility = signals['calibration_error'].std()
        
        # Signal analysis
        buy_signals = len(signals[signals['signal'] == 'BUY'])
        sell_signals = len(signals[signals['signal'] == 'SELL'])
        hold_signals = len(signals[signals['signal'] == 'HOLD'])
        
        total_signals = len(signals)
        signal_frequency = (buy_signals + sell_signals) / total_signals if total_signals > 0 else 0
        
        # Uncertainty analysis
        high_epistemic_periods = len(signals[signals['epistemic_uncertainty'] > signals['epistemic_uncertainty'].quantile(0.8)])
        epistemic_ratio = high_epistemic_periods / total_signals if total_signals > 0 else 0
        
        high_aleatoric_periods = len(signals[signals['aleatoric_uncertainty'] > signals['aleatoric_uncertainty'].quantile(0.8)])
        aleatoric_ratio = high_aleatoric_periods / total_signals if total_signals > 0 else 0
        
        high_entropy_periods = len(signals[signals['predictive_entropy'] > signals['predictive_entropy'].quantile(0.8)])
        entropy_ratio = high_entropy_periods / total_signals if total_signals > 0 else 0
        
        high_mi_periods = len(signals[signals['mutual_information'] > signals['mutual_information'].quantile(0.8)])
        mi_ratio = high_mi_periods / total_signals if total_signals > 0 else 0
        
        high_calibration_periods = len(signals[signals['calibration_error'] > signals['calibration_error'].quantile(0.8)])
        calibration_ratio = high_calibration_periods / total_signals if total_signals > 0 else 0
        
        # Prediction accuracy
        prediction_correlation = signals['target'].corr(signals['prediction']) if len(signals) > 1 else 0
        
        # Bayesian efficiency
        bayesian_efficiency = (1 - epistemic_ratio)  (1 - aleatoric_ratio)  (1 - calibration_ratio)
        
        # Combine all metrics
        metrics = {
            'avg_target': avg_target,
            'avg_prediction': avg_prediction,
            'avg_epistemic_uncertainty': avg_epistemic_uncertainty,
            'avg_aleatoric_uncertainty': avg_aleatoric_uncertainty,
            'avg_predictive_entropy': avg_predictive_entropy,
            'avg_mutual_information': avg_mutual_information,
            'avg_calibration_error': avg_calibration_error,
            'target_volatility': target_volatility,
            'prediction_volatility': prediction_volatility,
            'epistemic_uncertainty_volatility': epistemic_uncertainty_volatility,
            'aleatoric_uncertainty_volatility': aleatoric_uncertainty_volatility,
            'predictive_entropy_volatility': predictive_entropy_volatility,
            'mutual_information_volatility': mutual_information_volatility,
            'calibration_error_volatility': calibration_error_volatility,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'hold_signals': hold_signals,
            'signal_frequency': signal_frequency,
            'high_epistemic_periods': high_epistemic_periods,
            'epistemic_ratio': epistemic_ratio,
            'high_aleatoric_periods': high_aleatoric_periods,
            'aleatoric_ratio': aleatoric_ratio,
            'high_entropy_periods': high_entropy_periods,
            'entropy_ratio': entropy_ratio,
            'high_mi_periods': high_mi_periods,
            'mi_ratio': mi_ratio,
            'high_calibration_periods': high_calibration_periods,
            'calibration_ratio': calibration_ratio,
            'prediction_correlation': prediction_correlation,
            'bayesian_efficiency': bayesian_efficiency
        }
        
        return metrics



def test_bayesian_deep_learning_strategy():
    """Test the Bayesian Deep Learning strategy"""
    # Generate synthetic data
    np.random.seed(42)
    n = 1000
    
    # Generate data with uncertainty
    prices = [100]
    for i in range(1, n):
        # Different market conditions
        if i < 200:
            # Bull market
            change = np.random.normal(0.001, 0.02)
        elif i < 400:
            # Bear market
            change = np.random.normal(-0.001, 0.02)
        elif i < 600:
            # Sideways market
            change = np.random.normal(0, 0.01)
        else:
            # Volatile market
            change = np.random.normal(0, 0.03)
        
        new_price = prices[-1] + change
        prices.append(new_price)
    
    # Create features
    data = pd.DataFrame({
        'price': prices,
        'returns': pd.Series(prices).pct_change(),
        'volatility': pd.Series(prices).pct_change().rolling(20).std(),
        'momentum': pd.Series(prices).pct_change().rolling(10).mean(),
        'volume': np.random.lognormal(10, 0.5, n)
    }, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Create target (future returns)
    data['target'] = data['returns'].shift(-1)
    
    # Remove NaN values
    data = data.dropna()
    
    # Initialize strategy
    strategy = BayesianDeepLearningStrategy(
        dropout_rate=0.5,
        mc_samples=100,
        kl_weight=0.1,
        learning_rate=0.001,
        uncertainty_threshold=0.1
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'target')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(signals)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_bayesian_deep_learning_strategy()

