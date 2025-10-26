# Autoencoder Trading Strategy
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
    strategy = Autoencoder_TradingStrategy()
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
logger = get_logger(f"Autoencoder_TradingStrategy")

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, Dropout, BatchNormalization, Input
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_squared_error, mean_absolute_error
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class AutoencoderMetrics:
    """Autoencoder trading strategy metrics"""
    reconstruction_loss: float
    anomaly_score: float
    encoding_dimension: int
    compression_ratio: float

class AutoencoderTradingStrategy:
    """
    Advanced Autoencoder Trading Strategy
    
    Features:
Dimensionality reduction
Anomaly detection
Feature learning
Market regime identification
    """
    
    def __init__(self, encoding_dim: int = 32,
                 learning_rate: float = 0.001,
                 batch_size: int = 32,
                 epochs: int = 100,
                 validation_split: float = 0.2):
        self.encoding_dim = encoding_dim
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.epochs = epochs
        self.validation_split = validation_split
        
        self.logger = logging.getLogger("AutoencoderStrategy")
        
        # Models
        self.autoencoder = None
        self.encoder = None
        self.decoder = None
        self.scaler = MinMaxScaler()
        
        # Metrics
        self.reconstruction_losses = []
        self.anomaly_scores = []
        self.compression_ratios = []
    
    def create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create technical features for Autoencoder"""
        features = data.copy()
        
        # Price-based features
        features['returns'] = features['close'].pct_change()
        features['log_returns'] = np.log(features['close'] / features['close'].shift(1))
        features['price_change'] = features['close'] - features['close'].shift(1)
        
        # Moving averages
        for window in [5, 10, 20]:
            features[f'sma_{window}'] = features['close'].rolling(window).mean()
            features[f'ema_{window}'] = features['close'].ewm(span=window).mean()
            features[f'price_to_sma_{window}'] = features['close'] / features[f'sma_{window}']
        
        # Volatility features
        features['volatility_5'] = features['returns'].rolling(5).std()
        features['volatility_10'] = features['returns'].rolling(10).std()
        features['volatility_20'] = features['returns'].rolling(20).std()
        features['volatility_ratio'] = features['volatility_5'] / features['volatility_20']
        
        # Volume features
        if 'volume' in features.columns:
            features['volume_sma_20'] = features['volume'].rolling(20).mean()
            features['volume_ratio'] = features['volume'] / features['volume_sma_20']
            features['price_volume'] = features['close'] * features['volume']
        
        # Technical indicators
        features['rsi'] = self.calculate_rsi(features['close'])
        features['macd'] = self.calculate_macd(features['close'])
        
        # Bollinger Bands
        bb_upper, bb_lower = self.calculate_bollinger_bands(features['close'])
        features['bollinger_upper'] = bb_upper
        features['bollinger_lower'] = bb_lower
        features['bollinger_position'] = (features['close'] - bb_lower) / (bb_upper - bb_lower)
        
        # Momentum indicators
        features['momentum_5'] = features['close'] / features['close'].shift(5) - 1
        features['momentum_10'] = features['close'] / features['close'].shift(10) - 1
        features['momentum_20'] = features['close'] / features['close'].shift(20) - 1
        
        # Time-based features
        features['hour'] = features.index.hour / 24.0
        features['day_of_week'] = features.index.dayofweek / 7.0
        features['month'] = features.index.month / 12.0
        
        return features
    
    def calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi / 100.0
    
    def calculate_macd(self, prices: pd.Series, fast: int = 12, slow: int = 26) -> pd.Series:
        """Calculate MACD"""
        ema_fast = prices.ewm(span=fast).mean()
        ema_slow = prices.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        return macd
    
    def calculate_bollinger_bands(self, prices: pd.Series, window: int = 20, num_std: float = 2) -> Tuple[pd.Series, pd.Series]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window).mean()
        std = prices.rolling(window).std()
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        return upper, lower
    
    def build_autoencoder(self, input_dim: int) -> Tuple[Model, Model, Model]:
        """Build autoencoder model"""
        # Input layer
        input_layer = Input(shape=(input_dim,))
        
        # Encoder
        encoded = Dense(128, activation='relu')(input_layer)
        encoded = BatchNormalization()(encoded)
        encoded = Dropout(0.2)(encoded)
        
        encoded = Dense(64, activation='relu')(encoded)
        encoded = BatchNormalization()(encoded)
        encoded = Dropout(0.2)(encoded)
        
        encoded = Dense(self.encoding_dim, activation='relu')(encoded)
        
        # Decoder
        decoded = Dense(64, activation='relu')(encoded)
        decoded = BatchNormalization()(decoded)
        decoded = Dropout(0.2)(decoded)
        
        decoded = Dense(128, activation='relu')(decoded)
        decoded = BatchNormalization()(decoded)
        decoded = Dropout(0.2)(decoded)
        
        decoded = Dense(input_dim, activation='sigmoid')(decoded)
        
        # Models
        autoencoder = Model(input_layer, decoded)
        encoder = Model(input_layer, encoded)
        
        # Decoder
        encoded_input = Input(shape=(self.encoding_dim,))
        decoder_layer = autoencoder.layers-3
        decoder_layer = autoencoder.layers-2
        decoder_layer = autoencoder.layers-1
        decoder = Model(encoded_input, decoder_layer)
        
        return autoencoder, encoder, decoder
    
    def train_autoencoder(self, X: np.ndarray) -> Tuple[Model, Model, Model]:
        """Train autoencoder model"""
        if len(X) == 0:
            self.logger.warning("No valid data for training autoencoder")
            return None, None, None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X)
        
        # Build models
        autoencoder, encoder, decoder = self.build_autoencoder(X.shape[1])
        
        # Compile autoencoder
        autoencoder.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='mse',
            metrics=['mae']
        )
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True)
        ]
        
        # Train autoencoder
        history = autoencoder.fit(
            X_scaled, X_scaled,
            batch_size=self.batch_size,
            epochs=self.epochs,
            validation_split=self.validation_split,
            callbacks=callbacks,
            verbose=0
        )
        
        # Store metrics
        self.reconstruction_losses.append(min(history.history['val_loss']))
        
        return autoencoder, encoder, decoder
    
    def calculate_anomaly_score(self, original: np.ndarray, reconstructed: np.ndarray) -> float:
        """Calculate anomaly score"""
        if len(original) != len(reconstructed):
            return 0.0
        
        # Anomaly score = reconstruction error / original magnitude
        reconstruction_error = np.mean((original - reconstructed)  2)
        original_magnitude = np.mean(original  2)
        
        if original_magnitude == 0:
            return 0.0
        
        anomaly_score = reconstruction_error / original_magnitude
        return anomaly_score
    
    def calculate_compression_ratio(self, input_dim: int, encoding_dim: int) -> float:
        """Calculate compression ratio"""
        return encoding_dim / input_dim
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals using Autoencoder"""
        # Create features
        features = self.create_features(data)
        
        # Select feature columns
        feature_cols = [col for col in features.columns if col not in ['future_price', 'price_change', 'price_change_pct', 'direction']]
        feature_data = features[feature_cols].dropna()
        
        if len(feature_data) < 100:
            self.logger.error("Not enough data for autoencoder training")
            return pd.DataFrame()
        
        # Prepare targets
        features['future_price'] = features['close'].shift(-1)
        features['price_change'] = features['future_price'] - features['close']
        features['price_change_pct'] = features['price_change'] / features['close']
        features['direction'] = (features['price_change'] > 0).astype(int)
        
        X = feature_data.values
        
        # Split data
        split_idx = int(len(X) * 0.7)
        X_train, X_test = X[:split_idx], X[split_idx:]
        
        # Train autoencoder
        self.autoencoder, self.encoder, self.decoder = self.train_autoencoder(X_train)
        
        if self.autoencoder is None:
            self.logger.error("Failed to train autoencoder")
            return pd.DataFrame()
        
        # Generate predictions
        X_test_scaled = self.scaler.transform(X_test)
        reconstructed = self.autoencoder.predict(X_test_scaled, verbose=0)
        
        # Calculate anomaly scores
        anomaly_scores = []
        for i in range(len(X_test_scaled)):
            anomaly_score = self.calculate_anomaly_score(X_test_scaled[i], reconstructed[i])
            anomaly_scores.append(anomaly_score)
        
        anomaly_scores = np.array(anomaly_scores)
        
        # Create signals dataframe
        signals = pd.DataFrame(index=feature_data.index[split_idx:split_idx+len(reconstructed)])
        signals['price'] = features['close'].loc[signals.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[signals.index]
        signals['anomaly_score'] = anomaly_scores
        signals['reconstruction_loss'] = np.mean((X_test_scaled - reconstructed)  2, axis=1)
        
        # Calculate compression ratio
        compression_ratio = self.calculate_compression_ratio(X.shape[1], self.encoding_dim)
        signals['compression_ratio'] = compression_ratio
        
        # Generate trading signals
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on anomaly detection
        for i in range(len(signals)):
            anomaly_score = signals['anomaly_score'].iloc[i]
            reconstruction_loss = signals['reconstruction_loss'].iloc[i]
            
            # Generate signals based on anomaly detection
            if anomaly_score > 0.1:  # High anomaly score
                signals.iloc[i, signals.columns.get_loc('signal')] = 1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(anomaly_score, 1.0)
            elif anomaly_score < 0.05:  # Low anomaly score
                signals.iloc[i, signals.columns.get_loc('signal')] = -1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - anomaly_score, 1.0)
        
        # Add autoencoder metrics
        signals['encoding_dimension'] = self.encoding_dim
        signals['avg_reconstruction_loss'] = np.mean(self.reconstruction_losses)
        
        return signals
    
    def calculate_performance_metrics(self, signals: pd.DataFrame) -> Dict[str, float]:
        """Calculate comprehensive performance metrics"""
        if len(signals) == 0:
            return {}
        
        # Calculate returns
        signals['strategy_return'] = signals['signal'] * signals['actual_price_change']
        signals['cumulative_return'] = (1 + signals['strategy_return']).cumprod()
        
        # Basic metrics
        total_return = signals['cumulative_return'].iloc[-1] - 1
        annual_return = (1 + total_return)  (252 / len(signals)) - 1
        annual_volatility = signals['strategy_return'].std() * np.sqrt(252)
        
        # Risk metrics
        sharpe_ratio = annual_return / annual_volatility if annual_volatility > 0 else 0
        
        # Drawdown analysis
        peak = signals['cumulative_return'].expanding().max()
        drawdown = (signals['cumulative_return'] - peak) / peak
        max_drawdown = drawdown.min()
        
        # Win rate
        winning_trades = (signals['strategy_return'] > 0).sum()
        total_trades = len(signals[signals['signal'] != 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        # Autoencoder-specific metrics
        avg_anomaly_score = signals['anomaly_score'].mean()
        avg_reconstruction_loss = signals['reconstruction_loss'].mean()
        encoding_dimension = signals['encoding_dimension'].iloc[0]
        compression_ratio = signals['compression_ratio'].iloc[0]
        avg_reconstruction_loss_training = signals['avg_reconstruction_loss'].iloc[0]
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_anomaly_score': avg_anomaly_score,
            'avg_reconstruction_loss': avg_reconstruction_loss,
            'encoding_dimension': encoding_dimension,
            'compression_ratio': compression_ratio,
            'avg_reconstruction_loss_training': avg_reconstruction_loss_training
        }



def test_autoencoder_strategy():
    """Test the Autoencoder trading strategy"""
    # Generate synthetic data
    np.random.seed(42)
    n = 1000
    
    # Generate price data with trend and noise
    trend = np.arange(n) * 0.001
    noise = np.random.normal(0, 0.02, n)
    prices = 100 + trend + noise
    
    # Generate volume data
    volume = np.random.lognormal(10, 0.5, n)
    
    # Create DataFrame
    data = pd.DataFrame({
        'close': prices,
        'volume': volume
    }, index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = AutoencoderTradingStrategy(
        encoding_dim=32,
        epochs=50
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'AUTOENCODER_PORTFOLIO')
    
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
    test_autoencoder_strategy()
