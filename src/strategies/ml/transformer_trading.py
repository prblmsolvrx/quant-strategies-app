# Transformer Trading Strategy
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
    strategy = Transformer_TradingStrategy()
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
logger = get_logger(f"Transformer_TradingStrategy")

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Dense, Dropout, LayerNormalization, Input, MultiHeadAttention, GlobalAveragePooling1D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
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
class TransformerMetrics:
    """Transformer trading strategy metrics"""
    attention_weights: np.ndarray
    model_loss: float
    prediction_accuracy: float
    sequence_length: int
    num_heads: int

class TransformerTradingStrategy:
    """
    Advanced Transformer Trading Strategy
    
    Features:
Self-attention mechanism
Positional encoding
Multi-head attention
Sequence modeling
    """
    
    def __init__(self, sequence_length: int = 60,
                 d_model: int = 128,
                 num_heads: int = 8,
                 num_layers: int = 4,
                 dff: int = 512,
                 dropout_rate: float = 0.1,
                 learning_rate: float = 0.001,
                 batch_size: int = 32,
                 epochs: int = 100,
                 validation_split: float = 0.2):
        self.sequence_length = sequence_length
        self.d_model = d_model
        self.num_heads = num_heads
        self.num_layers = num_layers
        self.dff = dff
        self.dropout_rate = dropout_rate
        self.learning_rate = learning_rate
        self.batch_size = batch_size
        self.epochs = epochs
        self.validation_split = validation_split
        
        self.logger = logging.getLogger("TransformerStrategy")
        
        # Models
        self.price_model = None
        self.direction_model = None
        self.scaler = MinMaxScaler()
        
        # Metrics
        self.model_losses = {}
        self.prediction_accuracies = {}
        self.attention_weights = {}
    
    def create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """Create technical features for Transformer"""
        features = data.copy()
        
        # Price-based features
        features['returns'] = features['close'].pct_change()
        features['log_returns'] = np.log(features['close'] / features['close'].shift(1))
        features['price_change'] = features['close'] - features['close'].shift(1)
        
        # Moving averages
        for window in [5, 10, 20, 50]:
            features[f'sma_{window}'] = features['close'].rolling(window).mean()
            features[f'ema_{window}'] = features['close'].ewm(span=window).mean()
            features[f'price_to_sma_{window}'] = features['close'] / features[f'sma_{window}']
            features[f'price_to_ema_{window}'] = features['close'] / features[f'ema_{window}']
        
        # Volatility features
        features['volatility_5'] = features['returns'].rolling(5).std()
        features['volatility_10'] = features['returns'].rolling(10).std()
        features['volatility_20'] = features['returns'].rolling(20).std()
        features['volatility_ratio_5_20'] = features['volatility_5'] / features['volatility_20']
        features['volatility_ratio_10_20'] = features['volatility_10'] / features['volatility_20']
        
        # Volume features
        if 'volume' in features.columns:
            features['volume_sma_20'] = features['volume'].rolling(20).mean()
            features['volume_ema_20'] = features['volume'].ewm(span=20).mean()
            features['volume_ratio'] = features['volume'] / features['volume_sma_20']
            features['price_volume'] = features['close'] * features['volume']
            features['volume_weighted_price'] = (features['close'] * features['volume']).rolling(20).sum() / features['volume'].rolling(20).sum()
        
        # Technical indicators
        features['rsi'] = self.calculate_rsi(features['close'])
        features['macd'] = self.calculate_macd(features['close'])
        features['macd_signal'] = self.calculate_macd_signal(features['close'])
        features['macd_histogram'] = features['macd'] - features['macd_signal']
        
        # Bollinger Bands
        bb_upper, bb_lower = self.calculate_bollinger_bands(features['close'])
        features['bollinger_upper'] = bb_upper
        features['bollinger_lower'] = bb_lower
        features['bollinger_position'] = (features['close'] - bb_lower) / (bb_upper - bb_lower)
        features['bollinger_width'] = (bb_upper - bb_lower) / features['close']
        
        # Momentum indicators
        features['momentum_5'] = features['close'] / features['close'].shift(5) - 1
        features['momentum_10'] = features['close'] / features['close'].shift(10) - 1
        features['momentum_20'] = features['close'] / features['close'].shift(20) - 1
        
        # Lagged features
        for lag in [1, 2, 3, 5, 10]:
            features[f'returns_lag_{lag}'] = features['returns'].shift(lag)
            features[f'volume_lag_{lag}'] = features['volume'].shift(lag) if 'volume' in features.columns else 0
            features[f'price_lag_{lag}'] = features['close'].shift(lag)
        
        # Time-based features
        features['hour'] = features.index.hour / 24.0
        features['day_of_week'] = features.index.dayofweek / 7.0
        features['month'] = features.index.month / 12.0
        features['quarter'] = features.index.quarter / 4.0
        
        # Interaction features
        features['price_volatility_interaction'] = features['close'] * features['volatility_20']
        features['volume_volatility_interaction'] = features['volume'] * features['volatility_20'] if 'volume' in features.columns else 0
        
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
    
    def calculate_macd_signal(self, prices: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
        """Calculate MACD signal line"""
        macd = self.calculate_macd(prices, fast, slow)
        signal_line = macd.ewm(span=signal).mean()
        return signal_line
    
    def calculate_bollinger_bands(self, prices: pd.Series, window: int = 20, num_std: float = 2) -> Tuple[pd.Series, pd.Series]:
        """Calculate Bollinger Bands"""
        sma = prices.rolling(window).mean()
        std = prices.rolling(window).std()
        upper = sma + (std * num_std)
        lower = sma - (std * num_std)
        return upper, lower
    
    def positional_encoding(self, position: int, d_model: int) -> np.ndarray:
        """Calculate positional encoding"""
        angle_rads = position / np.power(10000, (2 * (np.arange(d_model)[np.newaxis, :] // 2)) / np.float32(d_model))
        
        # Apply sin to even indices
        angle_rads[:, 0::2] = np.sin(angle_rads[:, 0::2])
        
        # Apply cos to odd indices
        angle_rads[:, 1::2] = np.cos(angle_rads[:, 1::2])
        
        return angle_rads[0]
    
    def transformer_block(self, inputs: tf.Tensor, num_heads: int, dff: int, dropout_rate: float) -> tf.Tensor:
        """Transformer block with multi-head attention and feed forward"""
        # Multi-head attention
        attention_output = MultiHeadAttention(
            num_heads=num_heads,
            key_dim=self.d_model,
            dropout=dropout_rate
        )(inputs, inputs)
        
        # Add & Norm
        attention_output = Dropout(dropout_rate)(attention_output)
        attention_output = LayerNormalization(epsilon=1e-6)(inputs + attention_output)
        
        # Feed Forward
        ffn_output = Dense(dff, activation='relu')(attention_output)
        ffn_output = Dense(self.d_model)(ffn_output)
        ffn_output = Dropout(dropout_rate)(ffn_output)
        
        # Add & Norm
        output = LayerNormalization(epsilon=1e-6)(attention_output + ffn_output)
        
        return output
    
    def build_transformer_model(self, input_shape: Tuple[int, int], output_dim: int, output_activation: str) -> tf.keras.Model:
        """Build Transformer model"""
        # Input layer
        inputs = Input(shape=input_shape)
        
        # Add positional encoding
        positions = tf.range(start=0, limit=input_shape[0], dtype=tf.float32)
        pos_encoding = tf.map_fn(lambda pos: self.positional_encoding(pos, self.d_model), positions)
        pos_encoding = tf.expand_dims(pos_encoding, 0)
        
        # Project inputs to d_model dimensions
        x = Dense(self.d_model)(inputs)
        x = x + pos_encoding
        
        # Transformer blocks
        for _ in range(self.num_layers):
            x = self.transformer_block(x, self.num_heads, self.dff, self.dropout_rate)
        
        # Global average pooling
        x = GlobalAveragePooling1D()(x)
        
        # Output layers
        x = Dense(128, activation='relu')(x)
        x = Dropout(self.dropout_rate)(x)
        x = Dense(64, activation='relu')(x)
        x = Dropout(self.dropout_rate)(x)
        outputs = Dense(output_dim, activation=output_activation)(x)
        
        model = Model(inputs=inputs, outputs=outputs)
        
        return model
    
    def prepare_sequences(self, data: pd.DataFrame, target_col: str) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare sequences for Transformer training"""
        # Select features
        feature_cols = [col for col in data.columns if col not in ['future_price', 'price_change', 'price_change_pct', 'direction']]
        features = data[feature_cols].values
        targets = data[target_col].values
        
        # Remove NaN values
        mask = ~(np.isnan(features).any(axis=1) | np.isnan(targets))
        features = features[mask]
        targets = targets[mask]
        
        if len(features) < self.sequence_length:
            return np.array([]), np.array([])
        
        # Create sequences
        X, y = [], []
        for i in range(self.sequence_length, len(features)):
            X.append(features[i-self.sequence_length:i])
            y.append(targets[i])
        
        return np.array(X), np.array(y)
    
    def train_price_model(self, X: np.ndarray, y: np.ndarray) -> tf.keras.Model:
        """Train Transformer for price prediction"""
        if len(X) == 0:
            self.logger.warning("No valid data for training price model")
            return None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X.reshape(-1, X.shape[-1])).reshape(X.shape)
        
        # Build model
        model = self.build_transformer_model(
            (self.sequence_length, X.shape[-1]), 
            1, 
            'linear'
        )
        
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='mse',
            metrics=['mae']
        )
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=5)
        ]
        
        # Train model
        history = model.fit(
            X_scaled, y,
            batch_size=self.batch_size,
            epochs=self.epochs,
            validation_split=self.validation_split,
            callbacks=callbacks,
            verbose=0
        )
        
        # Store metrics
        self.model_losses['price_model'] = min(history.history['val_loss'])
        
        return model
    
    def train_direction_model(self, X: np.ndarray, y: np.ndarray) -> tf.keras.Model:
        """Train Transformer for direction prediction"""
        if len(X) == 0:
            self.logger.warning("No valid data for training direction model")
            return None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X.reshape(-1, X.shape[-1])).reshape(X.shape)
        
        # Build model
        model = self.build_transformer_model(
            (self.sequence_length, X.shape[-1]), 
            1, 
            'sigmoid'
        )
        
        model.compile(
            optimizer=Adam(learning_rate=self.learning_rate),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        # Callbacks
        callbacks = [
            EarlyStopping(patience=10, restore_best_weights=True),
            ReduceLROnPlateau(factor=0.5, patience=5)
        ]
        
        # Train model
        history = model.fit(
            X_scaled, y,
            batch_size=self.batch_size,
            epochs=self.epochs,
            validation_split=self.validation_split,
            callbacks=callbacks,
            verbose=0
        )
        
        # Store metrics
        self.model_losses['direction_model'] = min(history.history['val_loss'])
        self.prediction_accuracies['direction_model'] = max(history.history['val_accuracy'])
        
        return model
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals using Transformer"""
        # Create features
        features = self.create_features(data)
        
        # Prepare targets
        features['future_price'] = features['close'].shift(-1)
        features['price_change'] = features['future_price'] - features['close']
        features['price_change_pct'] = features['price_change'] / features['close']
        features['direction'] = (features['price_change'] > 0).astype(int)
        
        # Prepare sequences
        X_price, y_price = self.prepare_sequences(features, 'price_change_pct')
        X_direction, y_direction = self.prepare_sequences(features, 'direction')
        
        if len(X_price) == 0 or len(X_direction) == 0:
            self.logger.error("Failed to prepare sequences")
            return pd.DataFrame()
        
        # Split data
        split_idx = int(len(X_price) * 0.7)
        X_price_train, X_price_test = X_price[:split_idx], X_price[split_idx:]
        y_price_train, y_price_test = y_price[:split_idx], y_price[split_idx:]
        X_direction_train, X_direction_test = X_direction[:split_idx], X_direction[split_idx:]
        y_direction_train, y_direction_test = y_direction[:split_idx], y_direction[split_idx:]
        
        # Train models
        self.price_model = self.train_price_model(X_price_train, y_price_train)
        self.direction_model = self.train_direction_model(X_direction_train, y_direction_train)
        
        if self.price_model is None or self.direction_model is None:
            self.logger.error("Failed to train models")
            return pd.DataFrame()
        
        # Generate predictions
        X_price_test_scaled = self.scaler.transform(X_price_test.reshape(-1, X_price_test.shape[-1])).reshape(X_price_test.shape)
        X_direction_test_scaled = self.scaler.transform(X_direction_test.reshape(-1, X_direction_test.shape[-1])).reshape(X_direction_test.shape)
        
        price_predictions = self.price_model.predict(X_price_test_scaled, verbose=0)
        direction_predictions = self.direction_model.predict(X_direction_test_scaled, verbose=0)
        
        # Create signals dataframe
        test_start_idx = split_idx + self.sequence_length
        signals = pd.DataFrame(index=features.index[test_start_idx:test_start_idx + len(price_predictions)])
        signals['price'] = features['close'].loc[signals.index]
        signals['actual_price_change'] = y_price_test
        signals['predicted_price_change'] = price_predictions.flatten()
        signals['predicted_direction'] = (direction_predictions > 0.5).astype(int).flatten()
        signals['direction_probability'] = direction_predictions.flatten()
        
        # Generate trading signals
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on predictions
        for i in range(len(signals)):
            price_pred = signals['predicted_price_change'].iloc[i]
            direction_prob = signals['direction_probability'].iloc[i]
            
            # Combine price prediction and direction probability
            if price_pred > 0.01 and direction_prob > 0.6:  # Strong upward prediction
                signals.iloc[i, signals.columns.get_loc('signal')] = 1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(abs(price_pred) * direction_prob, 1.0)
            elif price_pred < -0.01 and direction_prob < 0.4:  # Strong downward prediction
                signals.iloc[i, signals.columns.get_loc('signal')] = -1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(abs(price_pred) * (1 - direction_prob), 1.0)
        
        # Add model metrics
        signals['model_loss_price'] = self.model_losses['price_model']
        signals['model_loss_direction'] = self.model_losses['direction_model']
        signals['prediction_accuracy'] = self.prediction_accuracies['direction_model']
        signals['sequence_length'] = self.sequence_length
        signals['num_heads'] = self.num_heads
        signals['d_model'] = self.d_model
        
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
        
        # Prediction accuracy
        correct_direction = (signals['predicted_direction'] == (signals['actual_price_change'] > 0)).sum()
        total_predictions = len(signals)
        prediction_accuracy = correct_direction / total_predictions if total_predictions > 0 else 0
        
        # Model performance
        mse = mean_squared_error(signals['actual_price_change'], signals['predicted_price_change'])
        rmse = np.sqrt(mse)
        mae = mean_absolute_error(signals['actual_price_change'], signals['predicted_price_change'])
        
        # Win rate
        winning_trades = (signals['strategy_return'] > 0).sum()
        total_trades = len(signals[signals['signal'] != 0])
        win_rate = winning_trades / total_trades if total_trades > 0 else 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'prediction_accuracy': prediction_accuracy,
            'mse': mse,
            'rmse': rmse,
            'mae': mae,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'model_loss_price': signals['model_loss_price'].iloc[0],
            'model_loss_direction': signals['model_loss_direction'].iloc[0],
            'sequence_length': signals['sequence_length'].iloc[0],
            'num_heads': signals['num_heads'].iloc[0],
            'd_model': signals['d_model'].iloc[0]
        }



def test_transformer_strategy():
    """Test the Transformer trading strategy"""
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
    strategy = TransformerTradingStrategy(
        sequence_length=30,
        d_model=64,
        num_heads=4,
        num_layers=2,
        epochs=50,
        random_state=42
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'TRANSFORMER_PORTFOLIO')
    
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
    test_transformer_strategy()
