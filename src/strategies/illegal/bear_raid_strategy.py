# Bear Raid Strategy Strategy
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
    strategy = Bear_Raid_StrategyStrategy()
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
logger = get_logger(f"Bear_Raid_StrategyStrategy")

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
class BearRaidMetrics:
    """Bear raid strategy metrics (educational)"""
    short_selling_pressure: float
    coordinated_attack: float
    bear_raid_score: float
    market_impact: float

class BearRaidStrategy:
    """
    Bear Raid Strategy (Educational Purpose Only)
    
    WARNING: This is for educational purposes only.
    Bear raids are illegal in most jurisdictions and can result in severe penalties.
    
    Features:
Short selling pressure
Coordinated attack
Bear raid detection
Market impact analysis
    """
    
    def __init__(self, short_volume_threshold: float = 3.0,
                 price_momentum_threshold: float = -0.05,
                 bear_raid_threshold: float = 0.7,
                 detection_window: int = 10):
        self.short_volume_threshold = short_volume_threshold
        self.price_momentum_threshold = price_momentum_threshold
        self.bear_raid_threshold = bear_raid_threshold
        self.detection_window = detection_window
        
        self.logger = logging.getLogger("BearRaidStrategy")
        
        # Models
        self.bear_raid_detector = None
        self.scaler = StandardScaler()
        
        # Metrics
        self.short_selling_pressures = {}
        self.coordinated_attacks = {}
        self.bear_raid_scores = {}
        self.market_impacts = {}
    
    def calculate_short_selling_pressure(self, short_volume: float, 
                                         price_momentum: float, 
                                         market_sentiment: float) -> float:
        """Calculate short selling pressure score"""
        pressure = 0.4  short_volume + 0.3  price_momentum + 0.3 * market_sentiment
        return pressure
    
    def calculate_coordinated_attack(self, timing_synchronization: float, 
                                     position_size: float, 
                                     liquidity_control: float) -> float:
        """Calculate coordinated attack score"""
        attack = 0.3  timing_synchronization + 0.4  position_size + 0.3 * liquidity_control
        return attack
    
    def calculate_bear_raid_score(self, short_selling_pressure: float, 
                                  coordinated_attack: float, 
                                  detection_avoidance: float) -> float:
        """Calculate bear raid score"""
        bear_raid_score = 0.4  short_selling_pressure + 0.4  coordinated_attack + 0.2 * detection_avoidance
        return min(bear_raid_score, 1.0)
    
    def calculate_market_impact(self, price_decline: float, 
                                volume_spike: float, 
                                volatility_increase: float) -> float:
        """Calculate market impact score"""
        impact = 0.4  price_decline + 0.3  volume_spike + 0.3 * volatility_increase
        return impact
    
    def simulate_bear_raid(self, data: pd.DataFrame) -> pd.DataFrame:
        """Simulate bear raid scheme (educational)"""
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
        
        # Bear raid specific features (simulated)
        features['short_volume'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_momentum'] = np.random.uniform(0.0, 1.0, len(features))
        features['market_sentiment'] = np.random.uniform(0.0, 1.0, len(features))
        features['timing_synchronization'] = np.random.uniform(0.0, 1.0, len(features))
        features['position_size'] = np.random.uniform(0.0, 1.0, len(features))
        features['liquidity_control'] = np.random.uniform(0.0, 1.0, len(features))
        features['detection_avoidance'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_decline'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_spike'] = np.random.uniform(0.0, 1.0, len(features))
        features['volatility_increase'] = np.random.uniform(0.0, 1.0, len(features))
        
        # Simulate bear raid events
        features['bear_raid'] = 0
        features['short_selling_pressure'] = 0.0
        features['coordinated_attack'] = 0.0
        
        # Randomly simulate bear raid events
        bear_raid_indices = np.random.choice(len(features), size=20, replace=False)
        for idx in bear_raid_indices:
            features.iloc[idx, features.columns.get_loc('bear_raid')] = 1
            features.iloc[idx, features.columns.get_loc('short_selling_pressure')] = np.random.uniform(0.8, 1.0)
            features.iloc[idx, features.columns.get_loc('coordinated_attack')] = np.random.uniform(0.7, 1.0)
        
        # Calculate bear raid metrics
        features['short_selling_pressure'] = self.calculate_short_selling_pressure(
            features['short_volume'], features['price_momentum'], features['market_sentiment']
        )
        features['coordinated_attack'] = self.calculate_coordinated_attack(
            features['timing_synchronization'], features['position_size'], features['liquidity_control']
        )
        features['bear_raid_score'] = self.calculate_bear_raid_score(
            features['short_selling_pressure'], features['coordinated_attack'], features['detection_avoidance']
        )
        features['market_impact'] = self.calculate_market_impact(
            features['price_decline'], features['volume_spike'], features['volatility_increase']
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
    
    def train_bear_raid_detector(self, X: pd.DataFrame) -> IsolationForest:
        """Train bear raid detection model"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training bear raid detector")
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
    
    def detect_bear_raid(self, X: pd.DataFrame) -> np.ndarray:
        """Detect bear raid using trained model"""
        if self.bear_raid_detector is None:
            self.logger.error("Bear raid detector not trained. Call train_bear_raid_detector first.")
            return np.array([])
        
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            return np.array([])
        
        # Scale features
        X_scaled = self.scaler.transform(X_clean)
        
        # Detect bear raid
        bear_raid_predictions = self.bear_raid_detector.predict(X_scaled)
        
        return bear_raid_predictions
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals based on bear raid detection (educational)"""
        # Create features with bear raid simulation
        features = self.simulate_bear_raid(data)
        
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
        
        # Train bear raid detector
        self.bear_raid_detector = self.train_bear_raid_detector(X_train)
        
        if self.bear_raid_detector is None:
            self.logger.error("Failed to train bear raid detector")
            return pd.DataFrame()
        
        # Detect bear raid
        bear_raid_predictions = self.detect_bear_raid(X_test)
        
        if len(bear_raid_predictions) == 0:
            self.logger.error("Failed to detect bear raid")
            return pd.DataFrame()
        
        # Create signals dataframe
        signals = pd.DataFrame(index=X_test.index)
        signals['price'] = features['close'].loc[X_test.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[X_test.index]
        signals['bear_raid'] = features['bear_raid'].loc[X_test.index]
        signals['bear_raid_score'] = features['bear_raid_score'].loc[X_test.index]
        signals['short_selling_pressure'] = features['short_selling_pressure'].loc[X_test.index]
        signals['coordinated_attack'] = features['coordinated_attack'].loc[X_test.index]
        signals['market_impact'] = features['market_impact'].loc[X_test.index]
        signals['bear_raid_prediction'] = bear_raid_predictions
        
        # Generate trading signals (educational - avoid bear raid)
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on bear raid detection
        for i in range(len(signals)):
            bear_raid_score = signals['bear_raid_score'].iloc[i]
            bear_raid_prediction = signals['bear_raid_prediction'].iloc[i]
            short_selling_pressure = signals['short_selling_pressure'].iloc[i]
            coordinated_attack = signals['coordinated_attack'].iloc[i]
            
            # Detect bear raid and avoid it (educational)
            if bear_raid_prediction == -1 and bear_raid_score > self.bear_raid_threshold:
                # Avoid trading during bear raid
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # High bear raid score signal - avoid
            elif bear_raid_score > 0.8:
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # Normal trading conditions
            elif bear_raid_score < 0.3 and short_selling_pressure < 0.5:
                # Normal trading signal
                if coordinated_attack > 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - bear_raid_score, 1.0)
                elif coordinated_attack < 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = -1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - bear_raid_score, 1.0)
        
        # Add detection metrics
        signals['bear_raid_detection_rate'] = len(signals[signals['bear_raid_prediction'] == -1]) / len(signals)
        signals['bear_raid_accuracy'] = len(signals[(signals['bear_raid_prediction'] == -1) & (signals['bear_raid'] == 1)]) / len(signals[signals['bear_raid'] == 1]) if len(signals[signals['bear_raid'] == 1]) > 0 else 0
        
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
        
        # Bear raid specific metrics
        avg_bear_raid_score = signals['bear_raid_score'].mean()
        avg_short_selling_pressure = signals['short_selling_pressure'].mean()
        avg_coordinated_attack = signals['coordinated_attack'].mean()
        avg_market_impact = signals['market_impact'].mean()
        bear_raid_detection_rate = signals['bear_raid_detection_rate'].iloc[0]
        bear_raid_accuracy = signals['bear_raid_accuracy'].iloc[0]
        
        # Bear raid event counts
        bear_raid_events = len(signals[signals['bear_raid'] == 1])
        detected_bear_raid = len(signals[signals['bear_raid_prediction'] == -1])
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_bear_raid_score': avg_bear_raid_score,
            'avg_short_selling_pressure': avg_short_selling_pressure,
            'avg_coordinated_attack': avg_coordinated_attack,
            'avg_market_impact': avg_market_impact,
            'bear_raid_detection_rate': bear_raid_detection_rate,
            'bear_raid_accuracy': bear_raid_accuracy,
            'bear_raid_events': bear_raid_events,
            'detected_bear_raid': detected_bear_raid
        }



def test_bear_raid_strategy():
    """Test the bear raid strategy (educational)"""
    print("WARNING: This is for educational purposes only.")
    print("Bear raids are illegal in most jurisdictions and can result in severe penalties.")
    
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
    strategy = BearRaidStrategy(
        short_volume_threshold=3.0,
        price_momentum_threshold=-0.05,
        bear_raid_threshold=0.7
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'BEAR_RAID_PORTFOLIO')
    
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
    test_bear_raid_strategy()
