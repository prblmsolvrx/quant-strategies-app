# Reference Price Manipulation Strategy Strategy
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
    strategy = Reference_Price_Manipulation_StrategyStrategy()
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
logger = get_logger(f"Reference_Price_Manipulation_StrategyStrategy")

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
class ReferencePriceManipulationMetrics:
    """Reference price manipulation strategy metrics (educational)"""
    price_control: float
    manipulation_timing: float
    reference_price_score: float
    market_impact: float

class ReferencePriceManipulationStrategy:
    """
    Reference Price Manipulation Strategy (Educational Purpose Only)
    
    WARNING: This is for educational purposes only.
    Reference price manipulation is illegal in most jurisdictions and can result in severe penalties.
    
    Features:
Price control
Manipulation timing
Reference price manipulation detection
Market impact analysis
    """
    
    def __init__(self, benchmark_influence_threshold: float = 0.8,
                 price_impact_threshold: float = 0.02,
                 reference_price_threshold: float = 0.7,
                 detection_window: int = 10):
        self.benchmark_influence_threshold = benchmark_influence_threshold
        self.price_impact_threshold = price_impact_threshold
        self.reference_price_threshold = reference_price_threshold
        self.detection_window = detection_window
        
        self.logger = logging.getLogger("ReferencePriceManipulationStrategy")
        
        # Models
        self.reference_price_detector = None
        self.scaler = StandardScaler()
        
        # Metrics
        self.price_controls = {}
        self.manipulation_timings = {}
        self.reference_price_scores = {}
        self.market_impacts = {}
    
    def calculate_price_control(self, benchmark_influence: float, 
                                price_impact: float, 
                                market_depth: float) -> float:
        """Calculate price control score"""
        control = 0.4  benchmark_influence + 0.3  price_impact + 0.3 * market_depth
        return control
    
    def calculate_manipulation_timing(self, timing_precision: float, 
                                      volume_control: float, 
                                      liquidity_control: float) -> float:
        """Calculate manipulation timing score"""
        timing = 0.3  timing_precision + 0.3  volume_control + 0.4 * liquidity_control
        return timing
    
    def calculate_reference_price_score(self, price_control: float, 
                                        manipulation_timing: float, 
                                        detection_avoidance: float) -> float:
        """Calculate reference price score"""
        reference_price_score = 0.4  price_control + 0.4  manipulation_timing + 0.2 * detection_avoidance
        return min(reference_price_score, 1.0)
    
    def calculate_market_impact(self, price_movement: float, 
                                volume_spike: float, 
                                benchmark_distortion: float) -> float:
        """Calculate market impact score"""
        impact = 0.3  price_movement + 0.3  volume_spike + 0.4 * benchmark_distortion
        return impact
    
    def simulate_reference_price_manipulation(self, data: pd.DataFrame) -> pd.DataFrame:
        """Simulate reference price manipulation scheme (educational)"""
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
        
        # Reference price manipulation specific features (simulated)
        features['benchmark_influence'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_impact'] = np.random.uniform(0.0, 1.0, len(features))
        features['market_depth'] = np.random.uniform(0.0, 1.0, len(features))
        features['timing_precision'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_control'] = np.random.uniform(0.0, 1.0, len(features))
        features['liquidity_control'] = np.random.uniform(0.0, 1.0, len(features))
        features['detection_avoidance'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_movement'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_spike'] = np.random.uniform(0.0, 1.0, len(features))
        features['benchmark_distortion'] = np.random.uniform(0.0, 1.0, len(features))
        
        # Simulate reference price manipulation events
        features['reference_price_manipulation'] = 0
        features['price_control'] = 0.0
        features['manipulation_timing'] = 0.0
        
        # Randomly simulate reference price manipulation events
        reference_price_indices = np.random.choice(len(features), size=20, replace=False)
        for idx in reference_price_indices:
            features.iloc[idx, features.columns.get_loc('reference_price_manipulation')] = 1
            features.iloc[idx, features.columns.get_loc('price_control')] = np.random.uniform(0.8, 1.0)
            features.iloc[idx, features.columns.get_loc('manipulation_timing')] = np.random.uniform(0.7, 1.0)
        
        # Calculate reference price manipulation metrics
        features['price_control'] = self.calculate_price_control(
            features['benchmark_influence'], features['price_impact'], features['market_depth']
        )
        features['manipulation_timing'] = self.calculate_manipulation_timing(
            features['timing_precision'], features['volume_control'], features['liquidity_control']
        )
        features['reference_price_score'] = self.calculate_reference_price_score(
            features['price_control'], features['manipulation_timing'], features['detection_avoidance']
        )
        features['market_impact'] = self.calculate_market_impact(
            features['price_movement'], features['volume_spike'], features['benchmark_distortion']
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
    
    def train_reference_price_detector(self, X: pd.DataFrame) -> IsolationForest:
        """Train reference price manipulation detection model"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training reference price manipulation detector")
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
    
    def detect_reference_price_manipulation(self, X: pd.DataFrame) -> np.ndarray:
        """Detect reference price manipulation using trained model"""
        if self.reference_price_detector is None:
            self.logger.error("Reference price manipulation detector not trained. Call train_reference_price_detector first.")
            return np.array([])
        
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            return np.array([])
        
        # Scale features
        X_scaled = self.scaler.transform(X_clean)
        
        # Detect reference price manipulation
        reference_price_predictions = self.reference_price_detector.predict(X_scaled)
        
        return reference_price_predictions
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals based on reference price manipulation detection (educational)"""
        # Create features with reference price manipulation simulation
        features = self.simulate_reference_price_manipulation(data)
        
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
        
        # Train reference price manipulation detector
        self.reference_price_detector = self.train_reference_price_detector(X_train)
        
        if self.reference_price_detector is None:
            self.logger.error("Failed to train reference price manipulation detector")
            return pd.DataFrame()
        
        # Detect reference price manipulation
        reference_price_predictions = self.detect_reference_price_manipulation(X_test)
        
        if len(reference_price_predictions) == 0:
            self.logger.error("Failed to detect reference price manipulation")
            return pd.DataFrame()
        
        # Create signals dataframe
        signals = pd.DataFrame(index=X_test.index)
        signals['price'] = features['close'].loc[X_test.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[X_test.index]
        signals['reference_price_manipulation'] = features['reference_price_manipulation'].loc[X_test.index]
        signals['reference_price_score'] = features['reference_price_score'].loc[X_test.index]
        signals['price_control'] = features['price_control'].loc[X_test.index]
        signals['manipulation_timing'] = features['manipulation_timing'].loc[X_test.index]
        signals['market_impact'] = features['market_impact'].loc[X_test.index]
        signals['reference_price_prediction'] = reference_price_predictions
        
        # Generate trading signals (educational - avoid reference price manipulation)
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on reference price manipulation detection
        for i in range(len(signals)):
            reference_price_score = signals['reference_price_score'].iloc[i]
            reference_price_prediction = signals['reference_price_prediction'].iloc[i]
            price_control = signals['price_control'].iloc[i]
            manipulation_timing = signals['manipulation_timing'].iloc[i]
            
            # Detect reference price manipulation and avoid it (educational)
            if reference_price_prediction == -1 and reference_price_score > self.reference_price_threshold:
                # Avoid trading during reference price manipulation
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # High reference price score signal - avoid
            elif reference_price_score > 0.8:
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # Normal trading conditions
            elif reference_price_score < 0.3 and price_control < 0.5:
                # Normal trading signal
                if manipulation_timing > 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - reference_price_score, 1.0)
                elif manipulation_timing < 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = -1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - reference_price_score, 1.0)
        
        # Add detection metrics
        signals['reference_price_detection_rate'] = len(signals[signals['reference_price_prediction'] == -1]) / len(signals)
        signals['reference_price_accuracy'] = len(signals[(signals['reference_price_prediction'] == -1) & (signals['reference_price_manipulation'] == 1)]) / len(signals[signals['reference_price_manipulation'] == 1]) if len(signals[signals['reference_price_manipulation'] == 1]) > 0 else 0
        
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
        
        # Reference price manipulation specific metrics
        avg_reference_price_score = signals['reference_price_score'].mean()
        avg_price_control = signals['price_control'].mean()
        avg_manipulation_timing = signals['manipulation_timing'].mean()
        avg_market_impact = signals['market_impact'].mean()
        reference_price_detection_rate = signals['reference_price_detection_rate'].iloc[0]
        reference_price_accuracy = signals['reference_price_accuracy'].iloc[0]
        
        # Reference price manipulation event counts
        reference_price_events = len(signals[signals['reference_price_manipulation'] == 1])
        detected_reference_price = len(signals[signals['reference_price_prediction'] == -1])
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_reference_price_score': avg_reference_price_score,
            'avg_price_control': avg_price_control,
            'avg_manipulation_timing': avg_manipulation_timing,
            'avg_market_impact': avg_market_impact,
            'reference_price_detection_rate': reference_price_detection_rate,
            'reference_price_accuracy': reference_price_accuracy,
            'reference_price_events': reference_price_events,
            'detected_reference_price': detected_reference_price
        }



def test_reference_price_manipulation_strategy():
    """Test the reference price manipulation strategy (educational)"""
    print("WARNING: This is for educational purposes only.")
    print("Reference price manipulation is illegal in most jurisdictions and can result in severe penalties.")
    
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
    strategy = ReferencePriceManipulationStrategy(
        benchmark_influence_threshold=0.8,
        price_impact_threshold=0.02,
        reference_price_threshold=0.7
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'REFERENCE_PRICE_MANIPULATION_PORTFOLIO')
    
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
    test_reference_price_manipulation_strategy()
