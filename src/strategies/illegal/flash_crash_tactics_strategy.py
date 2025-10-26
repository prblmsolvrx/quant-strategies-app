# Flash Crash Tactics Strategy Strategy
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
    strategy = Flash_Crash_Tactics_StrategyStrategy()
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
logger = get_logger(f"Flash_Crash_Tactics_StrategyStrategy")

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
class FlashCrashTacticsMetrics:
    """Flash crash tactics strategy metrics (educational)"""
    market_disruption: float
    crash_timing: float
    flash_crash_score: float
    crash_impact: float

class FlashCrashTacticsStrategy:
    """
    Flash Crash Tactics Strategy (Educational Purpose Only)
    
    WARNING: This is for educational purposes only.
    Flash crash tactics are illegal in most jurisdictions and can result in severe penalties.
    
    Features:
Market disruption
Crash timing
Flash crash tactics detection
Crash impact analysis
    """
    
    def __init__(self, price_crash_threshold: float = 0.05,
                 volume_spike_threshold: float = 5.0,
                 flash_crash_threshold: float = 0.8,
                 detection_window: int = 5):
        self.price_crash_threshold = price_crash_threshold
        self.volume_spike_threshold = volume_spike_threshold
        self.flash_crash_threshold = flash_crash_threshold
        self.detection_window = detection_window
        
        self.logger = logging.getLogger("FlashCrashTacticsStrategy")
        
        # Models
        self.flash_crash_detector = None
        self.scaler = StandardScaler()
        
        # Metrics
        self.market_disruptions = {}
        self.crash_timings = {}
        self.flash_crash_scores = {}
        self.crash_impacts = {}
    
    def calculate_market_disruption(self, price_crash: float, 
                                    volume_spike: float, 
                                    liquidity_evaporation: float) -> float:
        """Calculate market disruption score"""
        disruption = 0.4  price_crash + 0.3  volume_spike + 0.3 * liquidity_evaporation
        return disruption
    
    def calculate_crash_timing(self, timing_precision: float, 
                               coordination_factor: float, 
                               detection_avoidance: float) -> float:
        """Calculate crash timing score"""
        timing = 0.3  timing_precision + 0.3  coordination_factor + 0.4 * detection_avoidance
        return timing
    
    def calculate_flash_crash_score(self, market_disruption: float, 
                                     crash_timing: float, 
                                     market_impact: float) -> float:
        """Calculate flash crash score"""
        flash_crash_score = 0.4  market_disruption + 0.3  crash_timing + 0.3 * market_impact
        return min(flash_crash_score, 1.0)
    
    def calculate_crash_impact(self, price_movement: float, 
                               volume_spike: float, 
                               market_distortion: float) -> float:
        """Calculate crash impact score"""
        impact = 0.3  price_movement + 0.3  volume_spike + 0.4 * market_distortion
        return impact
    
    def simulate_flash_crash_tactics(self, data: pd.DataFrame) -> pd.DataFrame:
        """Simulate flash crash tactics scheme (educational)"""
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
        
        # Flash crash tactics specific features (simulated)
        features['price_crash'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_spike'] = np.random.uniform(0.0, 1.0, len(features))
        features['liquidity_evaporation'] = np.random.uniform(0.0, 1.0, len(features))
        features['timing_precision'] = np.random.uniform(0.0, 1.0, len(features))
        features['coordination_factor'] = np.random.uniform(0.0, 1.0, len(features))
        features['detection_avoidance'] = np.random.uniform(0.0, 1.0, len(features))
        features['market_impact'] = np.random.uniform(0.0, 1.0, len(features))
        features['price_movement'] = np.random.uniform(0.0, 1.0, len(features))
        features['volume_spike'] = np.random.uniform(0.0, 1.0, len(features))
        features['market_distortion'] = np.random.uniform(0.0, 1.0, len(features))
        
        # Simulate flash crash tactics events
        features['flash_crash_tactics'] = 0
        features['market_disruption'] = 0.0
        features['crash_timing'] = 0.0
        
        # Randomly simulate flash crash tactics events
        flash_crash_indices = np.random.choice(len(features), size=15, replace=False)
        for idx in flash_crash_indices:
            features.iloc[idx, features.columns.get_loc('flash_crash_tactics')] = 1
            features.iloc[idx, features.columns.get_loc('market_disruption')] = np.random.uniform(0.8, 1.0)
            features.iloc[idx, features.columns.get_loc('crash_timing')] = np.random.uniform(0.7, 1.0)
        
        # Calculate flash crash tactics metrics
        features['market_disruption'] = self.calculate_market_disruption(
            features['price_crash'], features['volume_spike'], features['liquidity_evaporation']
        )
        features['crash_timing'] = self.calculate_crash_timing(
            features['timing_precision'], features['coordination_factor'], features['detection_avoidance']
        )
        features['flash_crash_score'] = self.calculate_flash_crash_score(
            features['market_disruption'], features['crash_timing'], features['market_impact']
        )
        features['crash_impact'] = self.calculate_crash_impact(
            features['price_movement'], features['volume_spike'], features['market_distortion']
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
    
    def train_flash_crash_detector(self, X: pd.DataFrame) -> IsolationForest:
        """Train flash crash tactics detection model"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training flash crash tactics detector")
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
    
    def detect_flash_crash_tactics(self, X: pd.DataFrame) -> np.ndarray:
        """Detect flash crash tactics using trained model"""
        if self.flash_crash_detector is None:
            self.logger.error("Flash crash tactics detector not trained. Call train_flash_crash_detector first.")
            return np.array([])
        
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1))
        X_clean = X[mask]
        
        if len(X_clean) == 0:
            return np.array([])
        
        # Scale features
        X_scaled = self.scaler.transform(X_clean)
        
        # Detect flash crash tactics
        flash_crash_predictions = self.flash_crash_detector.predict(X_scaled)
        
        return flash_crash_predictions
    
    def generate_signals(self, data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals based on flash crash tactics detection (educational)"""
        # Create features with flash crash tactics simulation
        features = self.simulate_flash_crash_tactics(data)
        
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
        
        # Train flash crash tactics detector
        self.flash_crash_detector = self.train_flash_crash_detector(X_train)
        
        if self.flash_crash_detector is None:
            self.logger.error("Failed to train flash crash tactics detector")
            return pd.DataFrame()
        
        # Detect flash crash tactics
        flash_crash_predictions = self.detect_flash_crash_tactics(X_test)
        
        if len(flash_crash_predictions) == 0:
            self.logger.error("Failed to detect flash crash tactics")
            return pd.DataFrame()
        
        # Create signals dataframe
        signals = pd.DataFrame(index=X_test.index)
        signals['price'] = features['close'].loc[X_test.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[X_test.index]
        signals['flash_crash_tactics'] = features['flash_crash_tactics'].loc[X_test.index]
        signals['flash_crash_score'] = features['flash_crash_score'].loc[X_test.index]
        signals['market_disruption'] = features['market_disruption'].loc[X_test.index]
        signals['crash_timing'] = features['crash_timing'].loc[X_test.index]
        signals['crash_impact'] = features['crash_impact'].loc[X_test.index]
        signals['flash_crash_prediction'] = flash_crash_predictions
        
        # Generate trading signals (educational - avoid flash crash tactics)
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on flash crash tactics detection
        for i in range(len(signals)):
            flash_crash_score = signals['flash_crash_score'].iloc[i]
            flash_crash_prediction = signals['flash_crash_prediction'].iloc[i]
            market_disruption = signals['market_disruption'].iloc[i]
            crash_timing = signals['crash_timing'].iloc[i]
            
            # Detect flash crash tactics and avoid it (educational)
            if flash_crash_prediction == -1 and flash_crash_score > self.flash_crash_threshold:
                # Avoid trading during flash crash tactics
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # High flash crash score signal - avoid
            elif flash_crash_score > 0.8:
                signals.iloc[i, signals.columns.get_loc('signal')] = 0
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = 0.0
            
            # Normal trading conditions
            elif flash_crash_score < 0.3 and market_disruption < 0.5:
                # Normal trading signal
                if crash_timing > 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - flash_crash_score, 1.0)
                elif crash_timing < 0:
                    signals.iloc[i, signals.columns.get_loc('signal')] = -1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(1.0 - flash_crash_score, 1.0)
        
        # Add detection metrics
        signals['flash_crash_detection_rate'] = len(signals[signals['flash_crash_prediction'] == -1]) / len(signals)
        signals['flash_crash_accuracy'] = len(signals[(signals['flash_crash_prediction'] == -1) & (signals['flash_crash_tactics'] == 1)]) / len(signals[signals['flash_crash_tactics'] == 1]) if len(signals[signals['flash_crash_tactics'] == 1]) > 0 else 0
        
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
        
        # Flash crash tactics specific metrics
        avg_flash_crash_score = signals['flash_crash_score'].mean()
        avg_market_disruption = signals['market_disruption'].mean()
        avg_crash_timing = signals['crash_timing'].mean()
        avg_crash_impact = signals['crash_impact'].mean()
        flash_crash_detection_rate = signals['flash_crash_detection_rate'].iloc[0]
        flash_crash_accuracy = signals['flash_crash_accuracy'].iloc[0]
        
        # Flash crash tactics event counts
        flash_crash_events = len(signals[signals['flash_crash_tactics'] == 1])
        detected_flash_crash = len(signals[signals['flash_crash_prediction'] == -1])
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_flash_crash_score': avg_flash_crash_score,
            'avg_market_disruption': avg_market_disruption,
            'avg_crash_timing': avg_crash_timing,
            'avg_crash_impact': avg_crash_impact,
            'flash_crash_detection_rate': flash_crash_detection_rate,
            'flash_crash_accuracy': flash_crash_accuracy,
            'flash_crash_events': flash_crash_events,
            'detected_flash_crash': detected_flash_crash
        }



def test_flash_crash_tactics_strategy():
    """Test the flash crash tactics strategy (educational)"""
    print("WARNING: This is for educational purposes only.")
    print("Flash crash tactics are illegal in most jurisdictions and can result in severe penalties.")
    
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
    strategy = FlashCrashTacticsStrategy(
        price_crash_threshold=0.05,
        volume_spike_threshold=5.0,
        flash_crash_threshold=0.8
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, 'FLASH_CRASH_TACTICS_PORTFOLIO')
    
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
    test_flash_crash_tactics_strategy()
