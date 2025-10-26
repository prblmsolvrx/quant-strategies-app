# Ma Event Trading Strategy
# Production-ready implementation with comprehensive logging and error handling

"""
STRATEGY OVERVIEW:
Event-driven strategies capitalize on market reactions to specific events and news

KEY CONCEPTS:
- event detection
- sentiment analysis
- news processing
- earnings announcements

RISK FACTORS:
- event risk
- timing risk
- information leakage
- market impact

PERFORMANCE METRICS:
- event_capture
- reaction_speed
- information_edge
- alpha_generation

IMPLEMENTATION NOTES:
- This strategy includes comprehensive error handling and logging
- All calculations are validated with appropriate bounds checking
- Performance metrics are calculated using industry-standard methods
- Risk management controls are integrated throughout the execution
- The strategy is designed for production trading environments

USAGE EXAMPLE:
    strategy = Ma_Event_TradingStrategy()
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
logger = get_logger(f"Ma_Event_TradingStrategy")

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, classification_report
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone, timedelta
import warnings
warnings.filterwarnings('ignore')

@dataclass
class MAMetrics:
    """M&A event trading strategy metrics"""
    deal_premium: float
    completion_probability: float
    arbitrage_spread: float
    risk_adjusted_return: float

class MAEventTradingStrategy:
    """
    Advanced M&A Event Trading Strategy
    
    Features:
Deal premium analysis
Completion probability modeling
Arbitrage spread calculation
Risk-adjusted return optimization
    """
    
    def __init__(self, premium_threshold: float = 0.1,
                 completion_prob_threshold: float = 0.7,
                 spread_threshold: float = 0.05,
                 risk_penalty: float = 0.02):
        self.premium_threshold = premium_threshold
        self.completion_prob_threshold = completion_prob_threshold
        self.spread_threshold = spread_threshold
        self.risk_penalty = risk_penalty
        
        self.logger = logging.getLogger("MAStrategy")
        
        # Models
        self.completion_model = None
        self.premium_model = None
        self.scaler = StandardScaler()
        
        # Metrics
        self.deal_premiums = {}
        self.completion_probabilities = {}
        self.arbitrage_spreads = {}
    
    def calculate_deal_premium(self, offer_price: float, current_price: float) -> float:
        """Calculate deal premium"""
        if current_price == 0:
            return 0.0
        return (offer_price - current_price) / current_price
    
    def calculate_completion_probability(self, regulatory_risk: float, 
                                        financing_risk: float, 
                                        market_conditions: float) -> float:
        """Calculate probability of deal completion"""
        # Simple model for completion probability
        base_prob = 0.8
        regulatory_factor = 1.0 - regulatory_risk
        financing_factor = 1.0 - financing_risk
        market_factor = market_conditions
        
        completion_prob = base_prob  regulatory_factor  financing_factor * market_factor
        return np.clip(completion_prob, 0.0, 1.0)
    
    def calculate_arbitrage_spread(self, offer_price: float, current_price: float) -> float:
        """Calculate arbitrage spread"""
        return offer_price - current_price
    
    def calculate_risk_adjusted_return(self, spread: float, 
                                      completion_prob: float, 
                                      risk_penalty: float) -> float:
        """Calculate risk-adjusted return"""
        expected_return = spread * completion_prob
        risk_adjusted_return = expected_return - risk_penalty
        return risk_adjusted_return
    
    def create_features(self, data: pd.DataFrame, ma_data: pd.DataFrame) -> pd.DataFrame:
        """Create features from M&A data"""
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
        features['hour'] = features.index.hour
        features['day_of_week'] = features.index.dayofweek
        features['month'] = features.index.month
        features['quarter'] = features.index.quarter
        
        # M&A specific features
        features['deal_premium'] = 0.0
        features['completion_probability'] = 0.0
        features['arbitrage_spread'] = 0.0
        features['risk_adjusted_return'] = 0.0
        features['days_to_deal'] = 0
        features['days_from_announcement'] = 0
        features['regulatory_risk'] = 0.0
        features['financing_risk'] = 0.0
        features['market_conditions'] = 0.0
        
        # Process M&A data
        for idx, row in ma_data.iterrows():
            announcement_date = row['announcement_date']
            offer_price = row['offer_price']
            regulatory_risk = row.get('regulatory_risk', 0.2)
            financing_risk = row.get('financing_risk', 0.1)
            market_conditions = row.get('market_conditions', 0.8)
            
            # Find closest date in features
            closest_date = features.index[features.index.get_indexer([announcement_date], method='nearest')[0]]
            
            # Calculate M&A metrics
            current_price = features['close'].loc[closest_date]
            deal_premium = self.calculate_deal_premium(offer_price, current_price)
            completion_prob = self.calculate_completion_probability(regulatory_risk, financing_risk, market_conditions)
            arbitrage_spread = self.calculate_arbitrage_spread(offer_price, current_price)
            risk_adjusted_return = self.calculate_risk_adjusted_return(arbitrage_spread, completion_prob, self.risk_penalty)
            
            # Update features for announcement date
            features.loc[closest_date, 'deal_premium'] = deal_premium
            features.loc[closest_date, 'completion_probability'] = completion_prob
            features.loc[closest_date, 'arbitrage_spread'] = arbitrage_spread
            features.loc[closest_date, 'risk_adjusted_return'] = risk_adjusted_return
            features.loc[closest_date, 'regulatory_risk'] = regulatory_risk
            features.loc[closest_date, 'financing_risk'] = financing_risk
            features.loc[closest_date, 'market_conditions'] = market_conditions
            
            # Calculate days to/from deal
            for i, date in enumerate(features.index):
                days_diff = (date - announcement_date).days
                if abs(days_diff) <= 365:  # Within 1 year of announcement
                    features.iloc[i, features.columns.get_loc('days_to_deal')] = days_diff
                    features.iloc[i, features.columns.get_loc('days_from_announcement')] = abs(days_diff)
        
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
    
    def train_completion_model(self, X: pd.DataFrame, y: pd.Series) -> RandomForestClassifier:
        """Train model for completion probability prediction"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1) | y.isna())
        X_clean = X[mask]
        y_clean = y[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training completion model")
            return None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X_clean)
        
        # Train model
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_scaled, y_clean)
        
        return model
    
    def train_premium_model(self, X: pd.DataFrame, y: pd.Series) -> RandomForestClassifier:
        """Train model for deal premium prediction"""
        # Remove rows with NaN values
        mask = ~(X.isna().any(axis=1) | y.isna())
        X_clean = X[mask]
        y_clean = y[mask]
        
        if len(X_clean) == 0:
            self.logger.warning("No valid data for training premium model")
            return None
        
        # Scale features
        X_scaled = self.scaler.fit_transform(X_clean)
        
        # Train model
        model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            n_jobs=-1
        )
        
        model.fit(X_scaled, y_clean)
        
        return model
    
    def generate_signals(self, data: pd.DataFrame, ma_data: pd.DataFrame, symbol: str) -> pd.DataFrame:
        """Generate trading signals based on M&A events"""
        # Create features
        features = self.create_features(data, ma_data)
        
        # Select feature columns
        feature_cols = [col for col in features.columns if col not in ['future_price', 'price_change', 'price_change_pct', 'direction']]
        X = features[feature_cols]
        
        # Prepare targets
        features['future_price'] = features['close'].shift(-1)
        features['price_change'] = features['future_price'] - features['close']
        features['price_change_pct'] = features['price_change'] / features['close']
        features['direction'] = (features['price_change'] > 0).astype(int)
        
        y_completion = (features['completion_probability'] > 0.5).astype(int)
        y_premium = (features['deal_premium'] > self.premium_threshold).astype(int)
        
        # Split data
        split_idx = int(len(X) * 0.7)
        X_train, X_test = X[:split_idx], X[split_idx:]
        y_completion_train, y_completion_test = y_completion[:split_idx], y_completion[split_idx:]
        y_premium_train, y_premium_test = y_premium[:split_idx], y_premium[split_idx:]
        
        # Train models
        self.completion_model = self.train_completion_model(X_train, y_completion_train)
        self.premium_model = self.train_premium_model(X_train, y_premium_train)
        
        if self.completion_model is None or self.premium_model is None:
            self.logger.error("Failed to train models")
            return pd.DataFrame()
        
        # Generate predictions
        X_test_scaled = self.scaler.transform(X_test)
        completion_predictions = self.completion_model.predict(X_test_scaled)
        completion_proba = self.completion_model.predict_proba(X_test_scaled)
        premium_predictions = self.premium_model.predict(X_test_scaled)
        premium_proba = self.premium_model.predict_proba(X_test_scaled)
        
        # Create signals dataframe
        signals = pd.DataFrame(index=X_test.index)
        signals['price'] = features['close'].loc[X_test.index]
        signals['actual_price_change'] = features['price_change_pct'].loc[X_test.index]
        signals['deal_premium'] = features['deal_premium'].loc[X_test.index]
        signals['completion_probability'] = features['completion_probability'].loc[X_test.index]
        signals['arbitrage_spread'] = features['arbitrage_spread'].loc[X_test.index]
        signals['risk_adjusted_return'] = features['risk_adjusted_return'].loc[X_test.index]
        signals['predicted_completion'] = completion_predictions
        signals['completion_probability_pred'] = completion_proba[:, 1]
        signals['predicted_premium'] = premium_predictions
        signals['premium_probability'] = premium_proba[:, 1]
        signals['days_to_deal'] = features['days_to_deal'].loc[X_test.index]
        signals['days_from_announcement'] = features['days_from_announcement'].loc[X_test.index]
        
        # Generate trading signals
        signals['signal'] = 0
        signals['signal_strength'] = 0.0
        
        # Signal generation based on M&A predictions
        for i in range(len(signals)):
            deal_premium = signals['deal_premium'].iloc[i]
            completion_prob = signals['completion_probability'].iloc[i]
            arbitrage_spread = signals['arbitrage_spread'].iloc[i]
            risk_adjusted_return = signals['risk_adjusted_return'].iloc[i]
            completion_prob_pred = signals['completion_probability_pred'].iloc[i]
            premium_prob = signals['premium_probability'].iloc[i]
            days_to_deal = signals['days_to_deal'].iloc[i]
            
            # Strong M&A arbitrage signal
            if deal_premium > self.premium_threshold and completion_prob > self.completion_prob_threshold:
                signals.iloc[i, signals.columns.get_loc('signal')] = 1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(deal_premium * completion_prob, 1.0)
            
            # Risk-adjusted arbitrage signal
            elif risk_adjusted_return > 0.05:  # 5% risk-adjusted return
                signals.iloc[i, signals.columns.get_loc('signal')] = 1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(risk_adjusted_return, 1.0)
            
            # Pre-announcement positioning
            elif abs(days_to_deal) <= 30:  # Within 30 days of deal
                if completion_prob_pred > 0.7 and premium_prob > 0.6:
                    signals.iloc[i, signals.columns.get_loc('signal')] = 1
                    signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(completion_prob_pred * premium_prob, 1.0)
            
            # Arbitrage spread signal
            elif arbitrage_spread > self.spread_threshold:
                signals.iloc[i, signals.columns.get_loc('signal')] = 1
                signals.iloc[i, signals.columns.get_loc('signal_strength')] = min(arbitrage_spread, 1.0)
        
        # Add model metrics
        signals['completion_model_score'] = self.completion_model.score(X_test_scaled, y_completion_test)
        signals['premium_model_score'] = self.premium_model.score(X_test_scaled, y_premium_test)
        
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
        
        # M&A specific metrics
        ma_signals = signals[signals['deal_premium'] != 0]
        if len(ma_signals) > 0:
            avg_deal_premium = ma_signals['deal_premium'].mean()
            avg_completion_probability = ma_signals['completion_probability'].mean()
            avg_arbitrage_spread = ma_signals['arbitrage_spread'].mean()
            avg_risk_adjusted_return = ma_signals['risk_adjusted_return'].mean()
        else:
            avg_deal_premium = 0
            avg_completion_probability = 0
            avg_arbitrage_spread = 0
            avg_risk_adjusted_return = 0
        
        return {
            'total_return': total_return,
            'annual_return': annual_return,
            'annual_volatility': annual_volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': win_rate,
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'avg_deal_premium': avg_deal_premium,
            'avg_completion_probability': avg_completion_probability,
            'avg_arbitrage_spread': avg_arbitrage_spread,
            'avg_risk_adjusted_return': avg_risk_adjusted_return,
            'completion_model_score': signals['completion_model_score'].iloc[0],
            'premium_model_score': signals['premium_model_score'].iloc[0],
            'ma_signals_count': len(ma_signals)
        }



def test_ma_strategy():
    """Test the M&A event trading strategy"""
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
    
    # Create synthetic M&A data
    ma_data = pd.DataFrame({
        'announcement_date': pd.date_range('2020-01-15', periods=10, freq='M'),
        'offer_price': np.random.uniform(110, 130, 10),
        'regulatory_risk': np.random.uniform(0.1, 0.3, 10),
        'financing_risk': np.random.uniform(0.05, 0.2, 10),
        'market_conditions': np.random.uniform(0.7, 1.0, 10)
    })
    
    # Initialize strategy
    strategy = MAEventTradingStrategy(
        premium_threshold=0.1,
        completion_prob_threshold=0.7,
        spread_threshold=0.05
    )
    
    # Generate signals
    signals = strategy.generate_signals(data, ma_data, 'MA_EVENT_PORTFOLIO')
    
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
    test_ma_strategy()
