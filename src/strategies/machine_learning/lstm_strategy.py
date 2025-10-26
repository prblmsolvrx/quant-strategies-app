# Strategy implementation

LSTM strategies use recurrent neural networks for sequence prediction:

LSTM Cell: f_t = σ(W_f · [h_{t-1}, x_t] + b_f)

Trading Rules:
Train on sequential price data
Predict future price movements
Execute trades based on predictions

import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.optimizers import Adam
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
class LSTMMetrics:
    """LSTM strategy metrics"""
    mse: float
    mae: float
    prediction_accuracy: float
    model_performance: float

class LSTMStrategy:
    """
    Advanced LSTM Trading Strategy
    
    Features:
Sequence data preparation
LSTM model training
Prediction confidence analysis
Performance attribution
    """
    
    def __init__(self, sequence_length: int = 60,
                 lstm_units: int = 50,
                 dropout_rate: float = 0.2,
                 prediction_threshold: float = 0.6):
        self.sequence_length = sequence_length
        self.lstm_units = lstm_units
        self.dropout_rate = dropout_rate
        self.prediction_threshold = prediction_threshold
        
        self.logger = logging.getLogger("LSTMStrategy")
        
        # Strategy state
        self.model = None
        self.scaler = MinMaxScaler()
        self.predictions = {}
        self.trades = []
    
    def create_sequences(self, data: np.ndarray, 
                        sequence_length: int) -> Tuple[np.ndarray, np.ndarray]:
        """Create sequences for LSTM training"""
        X, y = [], []
        
        for i in range(sequence_length, len(data)):
            X.append(data[i-sequence_length:i])
            y.append(data[i])
        
        return np.array(X), np.array(y)
    
    def prepare_data(self, price_data: pd.Series, 
                    volume_data: pd.Series) -> Tuple[np.ndarray, np.ndarray]:
        """Prepare data for LSTM training"""
        # Combine price and volume data
        combined_data = pd.DataFrame({
            'price': price_data,
            'volume': volume_data,
            'returns': price_data.pct_change(),
            'volatility': price_data.rolling(window=20).std()
        }).dropna()
        
        # Scale the data
        scaled_data = self.scaler.fit_transform(combined_data.values)
        
        # Create sequences
        X, y = self.create_sequences(scaled_data, self.sequence_length)
        
        return X, y
    
    def build_model(self, input_shape: Tuple[int, int]) -> tf.keras.Model:
        """Build LSTM model"""
        model = Sequential([
            LSTM(self.lstm_units, return_sequences=True, input_shape=input_shape),
            Dropout(self.dropout_rate),
            LSTM(self.lstm_units, return_sequences=False),
            Dropout(self.dropout_rate),
            Dense(25),
            Dense(1)
        ])
        
        model.compile(optimizer=Adam(learning_rate=0.001), loss='mse')
        
        return model
    
    def train_model(self, X: np.ndarray, y: np.ndarray) -> Dict[str, float]:
        """Train LSTM model"""
        # Split data
        split_index = int(len(X) * 0.8)
        X_train, X_test = X[:split_index], X[split_index:]
        y_train, y_test = y[:split_index], y[split_index:]
        
        # Build model
        self.model = self.build_model((X.shape[1], X.shape[2]))
        
        # Train model
        history = self.model.fit(
            X_train, y_train,
            batch_size=32,
            epochs=50,
            validation_data=(X_test, y_test),
            verbose=0
        )
        
        # Make predictions
        y_pred = self.model.predict(X_test)
        
        # Calculate metrics
        mse = mean_squared_error(y_test, y_pred)
        mae = mean_absolute_error(y_test, y_pred)
        
        return {
            'mse': mse,
            'mae': mae,
            'train_loss': history.history['loss'][-1],
            'val_loss': history.history['val_loss'][-1]
        }
    
    def generate_predictions(self, price_data: pd.Series, 
                           volume_data: pd.Series) -> pd.DataFrame:
        """Generate predictions for new data"""
        # Prepare data
        combined_data = pd.DataFrame({
            'price': price_data,
            'volume': volume_data,
            'returns': price_data.pct_change(),
            'volatility': price_data.rolling(window=20).std()
        }).dropna()
        
        if len(combined_data) < self.sequence_length:
            return pd.DataFrame()
        
        # Scale the data
        scaled_data = self.scaler.transform(combined_data.values)
        
        # Create sequences for prediction
        X_pred = []
        for i in range(self.sequence_length, len(scaled_data)):
            X_pred.append(scaled_data[i-self.sequence_length:i])
        
        X_pred = np.array(X_pred)
        
        # Make predictions
        predictions = self.model.predict(X_pred)
        
        # Create results DataFrame
        results = pd.DataFrame(index=combined_data.index[self.sequence_length:])
        results['prediction'] = predictions.flatten()
        results['actual'] = combined_data['price'].iloc[self.sequence_length:].values
        
        # Calculate prediction accuracy
        results['prediction_accuracy'] = 1 - np.abs(results['prediction'] - results['actual']) / results['actual']
        
        return results
    
    def generate_signals(self, price_data: pd.Series, 
                        volume_data: pd.Series, 
                        symbol: str) -> pd.DataFrame:
        """Generate LSTM trading signals"""
        # Prepare data and train model
        X, y = self.prepare_data(price_data, volume_data)
        
        if len(X) == 0:
            return pd.DataFrame()
        
        # Train model
        training_results = self.train_model(X, y)
        
        # Generate predictions
        predictions = self.generate_predictions(price_data, volume_data)
        
        if len(predictions) == 0:
            return pd.DataFrame()
        
        # Generate signals
        signals = pd.DataFrame(index=predictions.index)
        signals['price'] = price_data.loc[predictions.index]
        signals['volume'] = volume_data.loc[predictions.index]
        signals['prediction'] = predictions['prediction']
        signals['actual'] = predictions['actual']
        signals['prediction_accuracy'] = predictions['prediction_accuracy']
        
        # Calculate price change prediction
        signals['price_change_pred'] = signals['prediction'] - signals['price']
        signals['price_change_actual'] = signals['actual'] - signals['price']
        
        # Trading signals based on predictions
        signals['trading_signal'] = 0
        signals.loc[
            (signals['price_change_pred'] > 0) & (signals['prediction_accuracy'] > self.prediction_threshold),
            'trading_signal'
        ] = 1  # Buy signal
        signals.loc[
            (signals['price_change_pred'] < 0) & (signals['prediction_accuracy'] > self.prediction_threshold),
            'trading_signal'
        ] = -1  # Sell signal
        
        # Entry and exit signals
        signals['entry_signal'] = signals['trading_signal'] != 0
        signals['exit_signal'] = signals['trading_signal'] == 0
        
        # Position tracking
        signals['position'] = 0
        signals['position_size'] = 0.0
        
        current_position = 0
        
        for i in range(len(signals)):
            if current_position == 0:
                # No position - look for entry
                if signals['entry_signal'].iloc[i]:
                    current_position = signals['trading_signal'].iloc[i]
            else:
                # In position - look for exit
                if signals['exit_signal'].iloc[i]:
                    current_position = 0
            
            signals.iloc[i, signals.columns.get_loc('position')] = current_position
            
            # Calculate position size based on prediction accuracy
            if current_position != 0:
                accuracy = signals['prediction_accuracy'].iloc[i]
                position_size = min(1.0, max(0.01, accuracy))
                signals.iloc[i, signals.columns.get_loc('position_size')] = position_size
        
        # Store results
        self.predictions[symbol] = predictions
        
        return signals
    
    def calculate_returns(self, signals: pd.DataFrame, 
                         price_data: pd.Series, symbol: str) -> pd.DataFrame:
        """Calculate strategy returns"""
        returns = signals.copy()
        
        # Calculate asset returns
        asset_returns = price_data.pct_change()
        
        # Calculate strategy returns
        returns['strategy_return'] = 0.0
        
        for i in range(1, len(returns)):
            if returns['position'].iloc[i-1] != 0:
                position_size = returns['position_size'].iloc[i-1]
                position = returns['position'].iloc[i-1]
                
                # Calculate portfolio return
                portfolio_return = 0.0
                
                if i < len(asset_returns):
                    asset_return = asset_returns.iloc[i]
                    portfolio_return = position_size  position  asset_return
                
                returns.iloc[i, returns.columns.get_loc('strategy_return')] = portfolio_return
        
        # Calculate cumulative returns
        returns['cumulative_return'] = (1 + returns['strategy_return']).cumprod()
        
        return returns
    
    def calculate_performance_metrics(self, returns: pd.DataFrame) -> Dict[str, float]:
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
        
        # LSTM specific metrics
        lstm_trades = returns[returns['position'] != 0]
        if len(lstm_trades) > 0:
            avg_prediction_accuracy = lstm_trades['prediction_accuracy'].mean()
            avg_mse = np.mean((lstm_trades['prediction'] - lstm_trades['actual'])  2)
            avg_mae = np.mean(np.abs(lstm_trades['prediction'] - lstm_trades['actual']))
        else:
            avg_prediction_accuracy = 0
            avg_mse = 0
            avg_mae = 0
        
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
            'avg_prediction_accuracy': avg_prediction_accuracy,
            'avg_mse': avg_mse,
            'avg_mae': avg_mae
        }



def test_lstm_strategy():
    """Test the LSTM strategy"""
    # Generate synthetic price and volume data
    np.random.seed(42)
    n = 1000
    
    # Generate price data with trend and noise
    base_trend = np.arange(n) * 0.001
    price_data = []
    for i in range(n):
        price = 100 + base_trend[i] + np.random.normal(0, 0.01)
        price_data.append(price)
    
    # Generate volume data
    volume_data = []
    for i in range(n):
        volume = 1000000 + np.random.normal(0, 100000)
        volume_data.append(volume)
    
    # Convert to Series
    price_series = pd.Series(price_data, 
                            index=pd.date_range('2020-01-01', periods=n, freq='D'))
    volume_series = pd.Series(volume_data, 
                             index=pd.date_range('2020-01-01', periods=n, freq='D'))
    
    # Initialize strategy
    strategy = LSTMStrategy(
        sequence_length=60,
        lstm_units=50,
        dropout_rate=0.2,
        prediction_threshold=0.6
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, volume_series, 'LSTM_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'LSTM_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_lstm_strategy()
