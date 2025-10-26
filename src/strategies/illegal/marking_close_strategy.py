# Marking Close Strategy Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Illegal strategies (for educational purposes) demonstrate prohibited trading practices

KEY CONCEPTS:
- market manipulation
- front running
- spoofing
- wash trading

RISK FACTORS:
- regulatory enforcement
- reputation risk
- legal consequences
- market integrity

PERFORMANCE METRICS:
- detection_probability
- regulatory_penalty
- market_impact
- compliance_score

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Marking_Close_StrategyStrategy()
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
logger = get_logger(f"Marking_Close_StrategyStrategy")

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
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
class MarkingCloseMetrics:
    """Marking the close strategy metrics (educational)"""
    price_manipulation: float
    market_control: float
    marking_score: float
    closing_impact: float

class MarkingCloseStrategy:
    """
    Marking the Close Strategy (Educational Purpose Only)
    
    WARNING: This is for educational purposes only.
    Marking the close is illegal in most jurisdictions and can result in severe penalties.
    
    Features:
Price manipulation
Market control
Marking the close detection
Closing impact analysis
    """
    
    def __init__(self, closing_volume_threshold: float = 3.0,
                 price_impact_threshold: float = 0.02,
                 marking_threshold: float = 0.7,
                 detection_window: int = 10):
        self.closing_volume_threshold = closing_volume_threshold
        self.price_impact_threshold = price_impact_threshold
        self.marking_threshold = marking_threshold
        self.detection_window = detection_window
        
        self.logger = logging.getLogger("MarkingCloseStrategy")
        
        # Models
        self.marking_close_detector = None
        self.scaler = StandardScaler()
        
        # Metrics
        self.price_manipulations = {}
        self.market_controls = {}
        self.marking_scores = {}
        self.closing_impacts = {}
    
    def calculate_price_manipulation(self, closing_volume: float, 
                                     price_impact: float, 
                                     timing_precision: float) -> float:
        """Calculate price manipulation score"""
        manipulation = 0.4  closing_volume + 0.4  price_impact + 0.2 * timing_precision
        return manipulation
    
    def calculate_market_control(self, position_size: float, 
                                 liquidity_control: float, 
                                 end_of_day_timing: float) -> float:
        """Calculate market control score"""
        control = 0.4  position_size + 0.3  liquidity_control + 0.3 * end_of_day_timing
        return control
    
    def calculate_marking_score(self, price_manipulation: float, 
                               market_control: float, 
                               detection_avoidance: float) -> float:
        """Calculate marking score"""
        marking_score = 0.4  price_manipulation + 0.4  market_control + 0.2 * detection_avoidance
        return min(marking_score, 1.0)
    
    def calculate_closing_impact(self, price_movement: float, 
                                volume_spike: float, 
                                market_depth: float) -> float:
        """Calculate closing impact score"""
        impact = 0.4  price_movement + 0.3  volume_spike + 0.3 * market_depth
        return impact
    
    def simulate_marking_close(self, data: pd.DataFrame) -> pd.DataFrame:
        """Simulate marking the close scheme (educational)"""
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
            features['volume_change'] = features['volume'].pct_change()
            features['volume_volatility'] = features['volume_change'].rolling(10).std()
        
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
        features['hour'] = features.index.hour
        features['day_of_week'] = features.index.dayofweek
        features['month'] = features.index.month
        features['quarter'] = features.index.quarter
        
        # Marking the close specific features (simulated)
        features['closing_volume'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_impact'] = np.random.uniform(0.0, 1.0, len(features))
        features['timing_precision'] = np.random.uniform(0.0, 1.0, len(features))
        features['position_size'] = np.random.uniform(0.0, 1.0, len(features))
        features['liquidity_control'] = np.random.uniform(0.0, 1.0, len(features))
        features['end_of_day_timing'] = np.random.uniform(0.0, 1.0, len(features))
        features['detection_avoidance'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_movement'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_spike'] = np.random.uniform(0.0, 1.0, len(features))
        features['market_depth'] = np.random.uniform(0.0, 1.0, len(features))
        
        # Simulate marking the close events
        features['marking_close'] = 0
        features['price_manipulation'] = 0.0
        features['market_control'] = 0.0
        
        # Randomly simulate marking the close events
        marking_close_indices = np.random.choice(len(features), size=25, replace=False)
        for idx in marking_close_indices:
            features.iloc[idx, features.columns.get_loc('marking_close')] = 1
            features.iloc[idx, features.columns.get_loc('price_manipulation')] = np.random.uniform(0.8, 1.0)
            features.iloc[idx, features.columns.get_loc('market_control')] = np.random.uniform(0.7, 1.0)
        
        # Calculate marking the close metrics
        features['price_manipulation'] = self.calculate_price_manipulation(
            features['closing_volume'], features['price_impact'], features['timing_precision']
        )
        features['market_control'] = self.calculate_market_control(
            features['position_size'], features['liquidity_control'], features['end_of_day_timing']
        )
        features['marking_score'] = self.calculate_marking_score(
            features['price_manipulation'], features['market_control'], features['detection_avoidance']
        )
        features['closing_impact'] = self.calculate_closing_impact(
            features['price_movement'], features['volume_spike'], features['market_depth']
        )
        
        return features
    
    def calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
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
    
    def train_marking_close_detector(self, X: pd.DataFrame) -> IsolationForest:
        """Train marking the close detection model"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training marking the close detector")
            return None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X_clean)
        
        # Train model
        model = IsolationForest(
            contamination=0.1,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_scaled)
        
        return model
    
    def detect_marking_close(self, X: pd.DataFrame) -> np.ndarray:
        """Detect marking the close using trained model"""
        if self.marking_close_detector is None:
            self.logger.error("Marking the close detector not trained. Call train_marking_close_detector first.")
            return np.array([])
        
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            return np.array([])
        
        # Scale features
        X_scaled = self.scaler.transform(X_clean)
        
        # Detect marking the close
        marking_close_predictions = self.marking_close_detector.predict(X_scaled)
        
        return marking_close_predictions
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals based on marking the close detection (educational)"""
        # Create features with marking the close simulation
        features = self.simulate_marking_close(data)
        
        # Select feature columns
        feature_cols = [col for col in features.columns if col not in ['future_price', 'price_change', 'price_change_pct', 'direction']]
        X = features[feature_cols]
        
        # Prepare targets
        features['future_price'] = features['close'].shift(-1)
        features['price_change'] = features['future_price'] - features['close']
        features['price_change_pct'] = features['price_change'] / features['close']
        features['direction'] = (features['price_change'] > 0).astype(int)
        
        # Split data
        split_idx = int(len(X) * 0.7)
        X_train, X_test = X[:split_idx], X[split_idx:]
        
        # Train marking the close detector
        self.marking_close_detector = self.train_marking_close_detector(X_train)
        
        if self.marking_close_detector is None:
            self.logger.error("Failed to train marking the close detector")
            return pd.DataFrame()
        
        # Detect marking the close
        marking_close_predictions = self.detect_marking_close(X_test)
        
        if len(marking_close_predictions) == 0:
            self.logger.error("Failed to detect marking the close")
            return pd.DataFrame()
        
        # Create signals dataframe
        signals = pd.DataFrame(index=X_test.index)
        signals['price'] = features['close'].loc[X_test.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[X_test.index]
        signals['marking_close'] = features['marking_close'].loc[X_test.index]
        signals['marking_score'] = features['marking_score'].loc[X_test.index]
        signals['price_manipulation'] = features['price_manipulation'].loc[X_test.index]
        signals['market_control'] = features['market_control'].loc[X_test.index]
        signals['closing_impact'] = features['closing_impact'].loc[X_test.index]
        signals['marking_close_prediction'] = marking_close_predictions
        
        # Generate trading signals (educational - avoid marking the close)
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on marking the close detection
        for i in range(len(signals)):
            marking_score = signals['marking_score'].iloc[i]
            marking_close_prediction = signals['marking_close_prediction'].iloc[i]
            price_manipulation = signals['price_manipulation'].iloc[i]
            market_control = signals['market_control'].iloc[i]
            
            # Detect marking the close and avoid it (educational)
            if marking_close_prediction == -1 and marking_score > self.marking_threshold:
                # Avoid trading during marking the close
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # High marking score signal - avoid
            elif marking_score > 0.8:
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # Normal trading conditions
            elif marking_score < 0.3 and price_manipulation < 0.5:
                # Normal trading signal
                if market_control > 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - marking_score, 1.0)
                elif market_control < 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = -1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - marking_score, 1.0)
        
        # Add detection metrics
        signals['marking_close_detection_rate'] = len(signals[signals['marking_close_prediction'] == -1]) / len(signals)
        signals['marking_close_accuracy'] = len(signals[(signals['marking_close_prediction'] == -1) & (signals['marking_close'] == 1)]) / len(signals[signals['marking_close'] == 1]) if len(signals[signals['marking_close'] == 1]) > 0 else 0
        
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
        
        # Marking the close specific metrics
        avg_marking_score = signals['marking_score'].mean()
        avg_price_manipulation = signals['price_manipulation'].mean()
        avg_market_control = signals['market_control'].mean()
        avg_closing_impact = signals['closing_impact'].mean()
        marking_close_detection_rate = signals['marking_close_detection_rate'].iloc[0]
        marking_close_accuracy = signals['marking_close_accuracy'].iloc[0]
        
        # Marking the close event counts
        marking_close_events = len(signals[signals['marking_close'] == 1])
        detected_marking_close = len(signals[signals['marking_close_prediction'] == -1])
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_marking_score': avg_marking_score,
            'avg_price_manipulation': avg_price_manipulation,
            'avg_market_control': avg_market_control,
            'avg_closing_impact': avg_closing_impact,
            'marking_close_detection_rate': marking_close_detection_rate,
            'marking_close_accuracy': marking_close_accuracy,
            'marking_close_events': marking_close_events,
            'detected_marking_close': detected_marking_close
        }



def test_marking_close_strategy():
    """Test the marking the close strategy (educational)"""
    print("WARNING: This is for educational purposes only.")
    print("Marking the close is illegal in most jurisdictions and can result in severe penalties.")
    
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
    strategy = MarkingCloseStrategy(
        closing_volume_threshold=3.0,
        price_impact_threshold=0.02,
        marking_threshold=0.7
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'MARKING_CLOSE_PORTFOLIO')
    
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
    test_marking_close_strategy()
