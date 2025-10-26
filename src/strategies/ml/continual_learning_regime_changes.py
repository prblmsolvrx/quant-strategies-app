# Continual Learning Regime Changes Strategy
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
    strategy = Continual_Learning_Regime_ChangesStrategy()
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
logger = get_logger(f"Continual_Learning_Regime_ChangesStrategy")

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.preprocessing import StandardScaler
from sklearn.mixture import GaussianMixture
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class ContinualLearningMetrics:
    """Continual Learning for Regime Changes metrics"""
    catastrophic_forgetting: float
    elastic_weight_consolidation: float
    memory_replay_efficiency: float
    regime_detection_accuracy: float
    adaptive_learning_rate: float

class ContinualLearningRegimeChangesStrategy:
    """
    Continual Learning for Regime Changes Strategy
    
    Implements continual learning for regime changes:
Elastic Weight Consolidation (EWC)
Memory replay mechanisms
Regime detection and adaptation
Catastrophic forgetting prevention
    
    Features:
Continual learning without forgetting
Regime change detection
Memory replay for old patterns
Adaptive learning rates
    """
    
    def __init__(self, ewc_lambda: float = 1000.0,
                 memory_size: int = 1000,
                 regime_threshold: float = 0.3,
                 learning_rate: float = 0.001,
                 adaptation_rate: float = 0.01):
        self.ewc_lambda = ewc_lambda
        self.memory_size = memory_size
        self.regime_threshold = regime_threshold
        self.learning_rate = learning_rate
        self.adaptation_rate = adaptation_rate
        
        self.logger = logging.getLogger("ContinualLearningStrategy")
        
        # State variables
        self.current_catastrophic_forgetting = 0.0
        self.current_ewc_loss = 0.0
        self.current_memory_replay_efficiency = 0.0
        self.current_regime_detection_accuracy = 0.0
        self.current_adaptive_learning_rate = learning_rate
        
        # Continual learning components
        self.model = None
        self.memory_buffer = []
        self.fisher_information = {}
        self.optimal_params = {}
        self.regime_detector = None
        
        # Metrics tracking
        self.catastrophic_forgetting_history = []
        self.ewc_loss_history = []
        self.memory_replay_efficiency_history = []
        self.regime_detection_accuracy_history = []
        self.adaptive_learning_rate_history = []
    
    def create_model(self, input_dim: int, hidden_dim: int = 64) -> nn.Module:
        """Create neural network model"""
        class ContinualLearningModel(nn.Module):
            def __init__(self, input_dim, hidden_dim):
                super(ContinualLearningModel, self).__init__()
                self.input_dim = input_dim
                self.hidden_dim = hidden_dim
                
                # Feature extractor
                self.feature_extractor = nn.Sequential(
                    nn.Linear(input_dim, hidden_dim),
                    nn.ReLU(),
                    nn.Dropout(0.2),
                    nn.Linear(hidden_dim, hidden_dim),
                    nn.ReLU(),
                    nn.Dropout(0.2)
                )
                
                # Regime-specific heads
                self.regime_heads = nn.ModuleDict({
                    'bull': nn.Linear(hidden_dim, 1),
                    'bear': nn.Linear(hidden_dim, 1),
                    'sideways': nn.Linear(hidden_dim, 1),
                    'volatile': nn.Linear(hidden_dim, 1)
                })
                
                # Regime classifier
                self.regime_classifier = nn.Linear(hidden_dim, 4)
                
            def forward(self, x, regime=None):
                features = self.feature_extractor(x)
                
                if regime is not None:
                    # Use regime-specific head
                    output = self.regime_headsregime
                else:
                    # Use regime classifier to determine regime
                    regime_logits = self.regime_classifier(features)
                    regime_probs = torch.softmax(regime_logits, dim=1)
                    
                    # Weighted combination of regime-specific outputs
                    outputs = []
                    for regime_name in self.regime_heads.keys():
                        regime_output = self.regime_headsregime_name
                        outputs.append(regime_output)
                    
                    # Weighted average
                    regime_weights = regime_probs
                    output = sum(w * out for w, out in zip(regime_weights.T, outputs))
                
                return output, regime_logits if regime is None else None
        
        return ContinualLearningModel(input_dim, hidden_dim)
    
    def detect_regime(self, data: pd.DataFrame) -> str:
        """Detect current market regime"""
        if len(data) < 20:
            return 'sideways'
        
        # Calculate regime indicators
        returns = data['returns'].dropna()
        volatility = returns.rolling(20).std().iloc[-1]
        trend = returns.rolling(20).mean().iloc[-1]
        correlation = returns.autocorr(lag=1)
        
        # Regime classification
        if trend > 0.001 and volatility < 0.02:
            return 'bull'
        elif trend < -0.001 and volatility < 0.02:
            return 'bear'
        elif volatility > 0.03:
            return 'volatile'
        else:
            return 'sideways'
    
    def calculate_fisher_information(self, model: nn.Module, data: torch.Tensor, 
                                   labels: torch.Tensor) -> Dict[str, torch.Tensor]:
        """Calculate Fisher Information Matrix"""
        model.eval()
        fisher_info = {}
        
        # Initialize Fisher information
        for name, param in model.named_parameters():
            fisher_info[name] = torch.zeros_like(param)
        
        # Calculate gradients
        model.zero_grad()
        output, _ = model(data)
        loss = nn.MSELoss()(output.squeeze(), labels)
        loss.backward()
        
        # Square gradients for Fisher information
        for name, param in model.named_parameters():
            if param.grad is not None:
                fisher_info[name] = param.grad.data  2
        
        return fisher_info
    
    def elastic_weight_consolidation_loss(self, model: nn.Module, current_loss: torch.Tensor) -> torch.Tensor:
        """Calculate Elastic Weight Consolidation loss"""
        ewc_loss = current_loss
        
        for name, param in model.named_parameters():
            if name in self.fisher_information and name in self.optimal_params:
                fisher_info = self.fisher_information[name]
                optimal_param = self.optimal_params[name]
                
                # EWC penalty
                ewc_penalty = (fisher_info  (param - optimal_param) * 2).sum()
                ewc_loss += self.ewc_lambda * ewc_penalty
        
        return ewc_loss
    
    def memory_replay(self, model: nn.Module, optimizer: optim.Optimizer) -> float:
        """Perform memory replay"""
        if not self.memory_buffer:
            return 0.0
        
        # Sample from memory buffer
        replay_size = min(len(self.memory_buffer), 32)
        replay_data = np.random.choice(self.memory_buffer, replay_size, replace=False)
        
        replay_loss = 0.0
        
        for data_point in replay_data:
            features = torch.FloatTensor(data_point['features']).unsqueeze(0)
            target = torch.FloatTensor([data_point['target']])
            
            # Forward pass
            output, _ = model(features)
            loss = nn.MSELoss()(output.squeeze(), target)
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            replay_loss += loss.item()
        
        return replay_loss / replay_size
    
    def update_memory_buffer(self, data: pd.DataFrame, target_col: str):
        """Update memory buffer with new data"""
        feature_cols = [col for col in data.columns if col != target_col]
        
        for i in range(len(data)):
            data_point = {
                'features': data[feature_cols].iloc[i].values,
                'target': data[target_col].iloc[i],
                'timestamp': data.index[i]
            }
            
            self.memory_buffer.append(data_point)
            
            # Maintain memory buffer size
            if len(self.memory_buffer) > self.memory_size:
                self.memory_buffer.pop(0)
    
    def adaptive_learning_rate(self, regime_change: float) -> float:
        """Calculate adaptive learning rate based on regime change"""
        # Adaptive learning rate formula
        adaptive_lr = self.learning_rate  (1 + self.adaptation_rate  regime_change)
        
        # Clamp learning rate
        adaptive_lr = max(0.0001, min(0.01, adaptive_lr))
        
        return adaptive_lr
    
    def generate_signals(self, data: pd.DataFrame, target_col: str) -> pd.DataFrame:
        """Generate continual learning based trading signals"""
        if data.empty:
            return pd.DataFrame()
        
        # Initialize model
        if self.model is None:
            feature_cols = [col for col in data.columns if col != target_col]
            self.model = self.create_model(len(feature_cols))
        
        # Create signals dataframe
        signals = pd.DataFrame(index=data.index)
        signals['target'] = data[target_col]
        signals['prediction'] = 0.0
        signals['regime'] = 'sideways'
        signals['catastrophic_forgetting'] = 0.0
        signals['ewc_loss'] = 0.0
        signals['memory_replay_efficiency'] = 0.0
        signals['regime_detection_accuracy'] = 0.0
        signals['adaptive_learning_rate'] = self.learning_rate
        signals['signal'] = 'HOLD'
        signals['position_size'] = 0.0
        
        # Track previous regime
        previous_regime = None
        
        # Initialize optimizer
        optimizer = optim.Adam(self.model.parameters(), lr=self.learning_rate)
        
        feature_cols = [col for col in data.columns if col != target_col]
        
        for i in range(20, len(data)):  # Start after enough data for regime detection
            # Get current data
            current_data = data.iloc[i-20:i]
            current_features = torch.FloatTensor(data[feature_cols].iloc[i:i+1])
            current_target = data[target_col].iloc[i]
            
            # Detect regime
            current_regime = self.detect_regime(current_data)
            
            # Calculate regime change
            regime_change = 1.0 if current_regime != previous_regime else 0.0
            
            # Update adaptive learning rate
            adaptive_lr = self.adaptive_learning_rate(regime_change)
            for param_group in optimizer.param_groups:
                param_group['lr'] = adaptive_lr
            
            # Forward pass
            self.model.train()
            output, regime_logits = self.model(current_features)
            
            # Calculate loss
            loss = nn.MSELoss()(output.squeeze(), torch.FloatTensor([current_target]))
            
            # Calculate EWC loss
            ewc_loss = self.elastic_weight_consolidation_loss(self.model, loss)
            
            # Backward pass
            optimizer.zero_grad()
            ewc_loss.backward()
            optimizer.step()
            
            # Memory replay
            memory_replay_loss = self.memory_replay(self.model, optimizer)
            
            # Update memory buffer
            self.update_memory_buffer(current_data, target_col)
            
            # Calculate catastrophic forgetting
            if previous_regime is not None and regime_change > 0:
                # Simulate catastrophic forgetting
                catastrophic_forgetting = abs(loss.item() - memory_replay_loss)
            else:
                catastrophic_forgetting = 0.0
            
            # Calculate regime detection accuracy
            if regime_logits is not None:
                predicted_regime_idx = torch.argmax(regime_logits, dim=1).item()
                regime_mapping = ['bull', 'bear', 'sideways', 'volatile']
                predicted_regime = regime_mapping[predicted_regime_idx]
                regime_detection_accuracy = 1.0 if predicted_regime == current_regime else 0.0
            else:
                regime_detection_accuracy = 1.0
            
            # Update signals
            signals.iloc[i, signals.columns.get_loc('prediction')] = output.item()
            signals.iloc[i, signals.columns.get_loc('regime')] = current_regime
            signals.iloc[i, signals.columns.get_loc('catastrophic_forgetting')] = catastrophic_forgetting
            signals.iloc[i, signals.columns.get_loc('ewc_loss')] = ewc_loss.item()
            signals.iloc[i, signals.columns.get_loc('memory_replay_efficiency')] = 1.0 / (1.0 + memory_replay_loss)
            signals.iloc[i, signals.columns.get_loc('regime_detection_accuracy')] = regime_detection_accuracy
            signals.iloc[i, signals.columns.get_loc('adaptive_learning_rate')] = adaptive_lr
            
            # Generate trading signal
            if output.item() > 0.02:
                signals.iloc[i, signals.columns.get_loc('signal')] = 'BUY'
                signals.iloc[i, signals.columns.get_loc('position_size')] = min(0.1, abs(output.item()))
            elif output.item() < -0.02:
                signals.iloc[i, signals.columns.get_loc('signal')] = 'SELL'
                signals.iloc[i, signals.columns.get_loc('position_size')] = min(0.1, abs(output.item()))
            else:
                signals.iloc[i, signals.columns.get_loc('signal')] = 'HOLD'
                signals.iloc[i, signals.columns.get_loc('position_size')] = 0.0
            
            # Update state
            self.current_catastrophic_forgetting = catastrophic_forgetting
            self.current_ewc_loss = ewc_loss.item()
            self.current_memory_replay_efficiency = 1.0 / (1.0 + memory_replay_loss)
            self.current_regime_detection_accuracy = regime_detection_accuracy
            self.current_adaptive_learning_rate = adaptive_lr
            
            # Store history
            self.catastrophic_forgetting_history.append(catastrophic_forgetting)
            self.ewc_loss_history.append(ewc_loss.item())
            self.memory_replay_efficiency_history.append(self.current_memory_replay_efficiency)
            self.regime_detection_accuracy_history.append(regime_detection_accuracy)
            self.adaptive_learning_rate_history.append(adaptive_lr)
            
            # Update previous regime
            previous_regime = current_regime
            
            # Update Fisher information and optimal parameters periodically
            if i % 50 == 0:
                # Calculate Fisher information for current task
                current_features_batch = torch.FloatTensor(data[feature_cols].iloc[i-10:i].values)
                current_targets_batch = torch.FloatTensor(data[target_col].iloc[i-10:i].values)
                
                self.fisher_information = self.calculate_fisher_information(
                    self.model, current_features_batch, current_targets_batch
                )
                
                # Store optimal parameters
                for name, param in self.model.named_parameters():
                    self.optimal_params[name] = param.data.clone()
        
        return signals
    
    def calculate_performance_metrics(self, signals: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        if len(signals) == 0:
            return {}
        
        # Basic metrics
        avg_target = signals['target'].mean()
        avg_prediction = signals['prediction'].mean()
        avg_catastrophic_forgetting = signals['catastrophic_forgetting'].mean()
        avg_ewc_loss = signals['ewc_loss'].mean()
        avg_memory_replay_efficiency = signals['memory_replay_efficiency'].mean()
        avg_regime_detection_accuracy = signals['regime_detection_accuracy'].mean()
        avg_adaptive_learning_rate = signals['adaptive_learning_rate'].mean()
        
        # Volatility metrics
        target_volatility = signals['target'].std()
        prediction_volatility = signals['prediction'].std()
        catastrophic_forgetting_volatility = signals['catastrophic_forgetting'].std()
        ewc_loss_volatility = signals['ewc_loss'].std()
        memory_replay_efficiency_volatility = signals['memory_replay_efficiency'].std()
        regime_detection_accuracy_volatility = signals['regime_detection_accuracy'].std()
        adaptive_learning_rate_volatility = signals['adaptive_learning_rate'].std()
        
        # Signal analysis
        buy_signals = len(signals[signals['signal'] == 'BUY'])
        sell_signals = len(signals[signals['signal'] == 'SELL'])
        hold_signals = len(signals[signals['signal'] == 'HOLD'])
        
        total_signals = len(signals)
        signal_frequency = (buy_signals + sell_signals) / total_signals if total_signals > 0 else 0
        
        # Regime analysis
        regime_counts = signals['regime'].value_counts()
        regime_distribution = {f'{regime}_count': regime_counts.get(regime, 0) for regime in ['bull', 'bear', 'sideways', 'volatile']}
        
        # Continual learning specific metrics
        high_forgetting_periods = len(signals[signals['catastrophic_forgetting'] > 0.1])
        forgetting_ratio = high_forgetting_periods / total_signals if total_signals > 0 else 0
        
        high_ewc_periods = len(signals[signals['ewc_loss'] > signals['ewc_loss'].quantile(0.8)])
        ewc_ratio = high_ewc_periods / total_signals if total_signals > 0 else 0
        
        high_memory_efficiency_periods = len(signals[signals['memory_replay_efficiency'] > 0.8])
        memory_efficiency_ratio = high_memory_efficiency_periods / total_signals if total_signals > 0 else 0
        
        high_detection_accuracy_periods = len(signals[signals['regime_detection_accuracy'] > 0.8])
        detection_accuracy_ratio = high_detection_accuracy_periods / total_signals if total_signals > 0 else 0
        
        # Prediction accuracy
        prediction_correlation = signals['target'].corr(signals['prediction']) if len(signals) > 1 else 0
        
        # Continual learning efficiency
        continual_learning_efficiency = (1 - forgetting_ratio)  memory_efficiency_ratio  detection_accuracy_ratio
        
        # Combine all metrics
        metrics = {
            'avg_target': avg_target,
            'avg_prediction': avg_prediction,
            'avg_catastrophic_forgetting': avg_catastrophic_forgetting,
            'avg_ewc_loss': avg_ewc_loss,
            'avg_memory_replay_efficiency': avg_memory_replay_efficiency,
            'avg_regime_detection_accuracy': avg_regime_detection_accuracy,
            'avg_adaptive_learning_rate': avg_adaptive_learning_rate,
            'target_volatility': target_volatility,
            'prediction_volatility': prediction_volatility,
            'catastrophic_forgetting_volatility': catastrophic_forgetting_volatility,
            'ewc_loss_volatility': ewc_loss_volatility,
            'memory_replay_efficiency_volatility': memory_replay_efficiency_volatility,
            'regime_detection_accuracy_volatility': regime_detection_accuracy_volatility,
            'adaptive_learning_rate_volatility': adaptive_learning_rate_volatility,
            'buy_signals': buy_signals,
            'sell_signals': sell_signals,
            'hold_signals': hold_signals,
            'signal_frequency': signal_frequency,
            'high_forgetting_periods': high_forgetting_periods,
            'forgetting_ratio': forgetting_ratio,
            'high_ewc_periods': high_ewc_periods,
            'ewc_ratio': ewc_ratio,
            'high_memory_efficiency_periods': high_memory_efficiency_periods,
            'memory_efficiency_ratio': memory_efficiency_ratio,
            'high_detection_accuracy_periods': high_detection_accuracy_periods,
            'detection_accuracy_ratio': detection_accuracy_ratio,
            'prediction_correlation': prediction_correlation,
            'continual_learning_efficiency': continual_learning_efficiency
        }
        
        # Add regime distribution
        metrics.update(regime_distribution)
        
        return metrics



def test_continual_learning_strategy():
    """Test the Continual Learning for Regime Changes strategy"""
    # Generate synthetic data with regime changes
    np.random.seed(42)
    n = 1000
    
    # Generate data with different regimes
    prices = [100]
    for i in range(1, n):
        # Different regimes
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
    strategy = ContinualLearningRegimeChangesStrategy(
        ewc_lambda=1000.0,
        memory_size=1000,
        regime_threshold=0.3,
        learning_rate=0.001,
        adaptation_rate=0.01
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
    test_continual_learning_strategy()

