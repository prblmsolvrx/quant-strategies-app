# Strategy implementation

Random Forest strategies use ensemble learning for price prediction:

Random Forest: RF = {T1, T2, ..., Tn} where each Ti is a decision tree

Trading Rules:
Train on historical features
Predict price movements
Execute trades based on predictions

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, mean_squared_error
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class RandomForestMetrics:
    """Random Forest strategy metrics"""
    accuracy: float
    feature_importance: Dict[str, float]
    prediction_confidence: float
    model_performance: float

class RandomForestStrategy:
    """
    Advanced Random Forest Trading Strategy
    
    Features:
Feature engineering
Model training and validation
Prediction confidence analysis
Performance attribution
    """
    
    def __init__(self, n_estimators: int = 100,
                 max_depth: int = 10,
                 min_samples_split: int = 5,
                 prediction_threshold: float = 0.6):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.prediction_threshold = prediction_threshold
        
        self.logger = logging.getLogger("RandomForestStrategy")
        
        # Strategy state
        self.model = None
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.predictions = {}
        self.trades = []
    
    def create_features(self, price_data: pd.Series, 
                       volume_data: pd.Series) -> pd.DataFrame:
        """Create technical features for the model"""
        features = pd.DataFrame(index=price_data.index)
        
        # Price features
        features['price'] = price_data
        features['returns'] = price_data.pct_change()
        features['log_returns'] = np.log(price_data / price_data.shift(1))
        
        # Moving averages
        features['sma_5'] = price_data.rolling(window=5).mean()
        features['sma_10'] = price_data.rolling(window=10).mean()
        features['sma_20'] = price_data.rolling(window=20).mean()
        features['ema_5'] = price_data.ewm(span=5).mean()
        features['ema_10'] = price_data.ewm(span=10).mean()
        
        # Price ratios
        features['price_sma5_ratio'] = price_data / features['sma_5']
        features['price_sma20_ratio'] = price_data / features['sma_20']
        features['sma5_sma20_ratio'] = features['sma_5'] / features['sma_20']
        
        # Volatility features
        features['volatility_5'] = price_data.rolling(window=5).std()
        features['volatility_10'] = price_data.rolling(window=10).std()
        features['volatility_20'] = price_data.rolling(window=20).std()
        
        # Volume features
        features['volume'] = volume_data
        features['volume_sma_5'] = volume_data.rolling(window=5).mean()
        features['volume_ratio'] = volume_data / features['volume_sma_5']
        
        # Technical indicators
        features['rsi'] = self.calculate_rsi(price_data)
        features['macd'] = self.calculate_macd(price_data)
        features['bollinger_upper'] = self.calculate_bollinger_bands(price_data)[0]
        features['bollinger_lower'] = self.calculate_bollinger_bands(price_data)[1]
        features['bollinger_position'] = (price_data - features['bollinger_lower']) / (features['bollinger_upper'] - features['bollinger_lower'])
        
        # Lagged features
        for lag in [1, 2, 3, 5]:
            features[f'returns_lag_{lag}'] = features['returns'].shift(lag)
            features[f'volume_lag_{lag}'] = features['volume'].shift(lag)
        
        return features
    
    def calculate_rsi(self, price: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI indicator"""
        delta = price.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def calculate_macd(self, price: pd.Series, 
                       fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
        """Calculate MACD indicator"""
        ema_fast = price.ewm(span=fast).mean()
        ema_slow = price.ewm(span=slow).mean()
        macd = ema_fast - ema_slow
        return macd
    
    def calculate_bollinger_bands(self, price: pd.Series, 
                                 window: int = 20, std_dev: float = 2) -> Tuple[pd.Series, pd.Series]:
        """Calculate Bollinger Bands"""
        sma = price.rolling(window=window).mean()
        std = price.rolling(window=window).std()
        upper_band = sma + (std * std_dev)
        lower_band = sma - (std * std_dev)
        return upper_band, lower_band
    
    def prepare_target(self, price_data: pd.Series, 
                      horizon: int = 1) -> pd.Series:
        """Prepare target variable for prediction"""
        # Future returns
        future_returns = price_data.shift(-horizon) / price_data - 1
        
        # Binary classification: 1 if positive return, 0 if negative
        target = (future_returns > 0).astype(int)
        
        return target
    
    def train_model(self, features: pd.DataFrame, 
                   target: pd.Series) -> Dict[str, float]:
        """Train Random Forest model"""
        # Remove NaN values
        data = pd.concat([features, target], axis=1).dropna()
        X = data[features.columns]
        y = data[target.name]
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train Random Forest
        self.model = RandomForestClassifier(
            n_estimators=self.n_estimators,
            max_depth=self.max_depth,
            min_samples_split=self.min_samples_split,
            random_state=42
        )
        
        self.model.fit(X_train_scaled, y_train)
        
        # Make predictions
        y_pred = self.model.predict(X_test_scaled)
        y_pred_proba = self.model.predict_proba(X_test_scaled)
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        
        # Feature importance
        feature_importance = dict(zip(features.columns, self.model.feature_importances_))
        self.feature_importance = feature_importance
        
        return {
            'accuracy': accuracy,
            'feature_importance': feature_importance,
            'test_size': len(X_test)
        }
    
    def generate_predictions(self, features: pd.DataFrame) -> pd.DataFrame:
        """Generate predictions for new data"""
        # Remove NaN values
        data = features.dropna()
        
        if len(data) == 0:
            return pd.DataFrame()
        
        # Scale features
        X_scaled = self.scaler.transform(data)
        
        # Make predictions
        predictions = self.model.predict(X_scaled)
        prediction_proba = self.model.predict_proba(X_scaled)
        
        # Create results DataFrame
        results = pd.DataFrame(index=data.index)
        results['prediction'] = predictions
        results['prediction_proba'] = prediction_proba[:, 1]  # Probability of positive class
        results['confidence'] = np.max(prediction_proba, axis=1)
        
        return results
    
    def generate_signals(self, price_data: pd.Series, 
                        volume_data: pd.Series, 
                        symbol: str) -> pd.DataFrame:
        """Generate Random Forest trading signals"""
        # Create features
        features = self.create_features(price_data, volume_data)
        
        # Prepare target
        target = self.prepare_target(price_data)
        
        # Train model
        training_results = self.train_model(features, target)
        
        # Generate predictions
        predictions = self.generate_predictions(features)
        
        if len(predictions) == 0:
            return pd.DataFrame()
        
        # Generate signals
        signals = pd.DataFrame(index=predictions.index)
        signals['price'] = price_data.loc[predictions.index]
        signals['volume'] = volume_data.loc[predictions.index]
        signals['prediction'] = predictions['prediction']
        signals['prediction_proba'] = predictions['prediction_proba']
        signals['confidence'] = predictions['confidence']
        
        # Trading signals based on predictions and confidence
        signals['trading_signal'] = 0
        signals.loc[
            (signals['prediction'] == 1) & (signals['confidence'] > self.prediction_threshold),
            'trading_signal'
        ] = 1  # Buy signal
        signals.loc[
            (signals['prediction'] == 0) & (signals['confidence'] > self.prediction_threshold),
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
            
            # Calculate position size based on confidence
            if current_position != 0:
                confidence = signals['confidence'].iloc[i]
                position_size = min(1.0, max(0.01, confidence))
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
        
        # Random Forest specific metrics
        rf_trades = returns[returns['position'] != 0]
        if len(rf_trades) > 0:
            avg_accuracy = rf_trades['confidence'].mean()
            avg_prediction_proba = rf_trades['prediction_proba'].mean()
            avg_confidence = rf_trades['confidence'].mean()
        else:
            avg_accuracy = 0
            avg_prediction_proba = 0
            avg_confidence = 0
        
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
            'avg_accuracy': avg_accuracy,
            'avg_prediction_proba': avg_prediction_proba,
            'avg_confidence': avg_confidence
        }



def test_random_forest_strategy():
    """Test the Random Forest strategy"""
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
    strategy = RandomForestStrategy(
        n_estimators=100,
        max_depth=10,
        prediction_threshold=0.6
    )
    
    # Generate signals
    signals = strategy.generate_signals(price_series, volume_series, 'RANDOM_FOREST_PORTFOLIO')
    
    if len(signals) > 0:
        print(f"Generated {len(signals)} signals")
        
        # Calculate returns
        returns = strategy.calculate_returns(signals, price_series, 'RANDOM_FOREST_PORTFOLIO')
        
        # Calculate performance metrics
        metrics = strategy.calculate_performance_metrics(returns)
        
        print(f"\nPerformance Metrics:")
        for metric, value in metrics.items():
            if isinstance(value, float):
                print(f"{metric}: {value:.4f}")
            else:
                print(f"{metric}: {value}")

if __name__ == "__main__":
    test_random_forest_strategy()
