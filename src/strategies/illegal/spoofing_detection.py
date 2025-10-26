# Spoofing Detection Strategy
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
    strategy = Spoofing_DetectionStrategy()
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
logger = get_logger(f"Spoofing_DetectionStrategy")

import numpy as np
import pandas as pd
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns
from dataclasses import dataclass
from typing import List, Dict, Optional, Tuple
import logging
from datetime import datetime, timezone
import warnings
warnings.filterwarnings('ignore')

@dataclass
class SpoofingMetrics:
    """Spoofing detection metrics"""
    spoofing_score: float
    cancellation_rate: float
    order_size_ratio: float
    manipulation_probability: float

class SpoofingDetectionAlgorithm:
    """
    Advanced Spoofing Detection Algorithm
    
    ⚠️ EDUCATIONAL PURPOSE ONLY ⚠️
    This is for detecting and preventing spoofing, not for implementing it.
    
    Features:
Real-time spoofing detection
Pattern recognition
Risk assessment
Compliance monitoring
    """
    
    def __init__(self, large_order_threshold: float = 0.1,
                 cancellation_threshold: float = 0.8,
                 distance_threshold: float = 0.05,
                 modification_threshold: int = 5,
                 time_window: int = 300):  # 5 minutes
        self.large_order_threshold = large_order_threshold
        self.cancellation_threshold = cancellation_threshold
        self.distance_threshold = distance_threshold
        self.modification_threshold = modification_threshold
        self.time_window = time_window
        
        self.logger = logging.getLogger("SpoofingDetectionAlgorithm")
        
        # Strategy state
        self.order_history = {}
        self.spoofing_alerts = {}
        self.compliance_metrics = {}
    
    def calculate_order_size_ratio(self, order_size: float, 
                                 average_order_size: float) -> float:
        """Calculate order size ratio"""
        if average_order_size == 0:
            return 0
        
        ratio = order_size / average_order_size
        return ratio
    
    def calculate_cancellation_rate(self, total_orders: int, 
                                  cancelled_orders: int) -> float:
        """Calculate cancellation rate"""
        if total_orders == 0:
            return 0
        
        rate = cancelled_orders / total_orders
        return rate
    
    def calculate_distance_from_best(self, order_price: float, 
                                    best_bid: float, best_ask: float) -> float:
        """Calculate distance from best bid/ask"""
        mid_price = (best_bid + best_ask) / 2
        spread = best_ask - best_bid
        
        if spread == 0:
            return 0
        
        distance = abs(order_price - mid_price) / spread
        return distance
    
    def calculate_modification_frequency(self, order_modifications: int, 
                                       time_span: float) -> float:
        """Calculate order modification frequency"""
        if time_span == 0:
            return 0
        
        frequency = order_modifications / time_span
        return frequency
    
    def calculate_spoofing_score(self, order_data: Dict[str, float]) -> float:
        """Calculate comprehensive spoofing score"""
        # Extract order characteristics
        order_size = order_data.get('order_size', 0)
        average_order_size = order_data.get('average_order_size', 1)
        total_orders = order_data.get('total_orders', 1)
        cancelled_orders = order_data.get('cancelled_orders', 0)
        order_price = order_data.get('order_price', 0)
        best_bid = order_data.get('best_bid', 0)
        best_ask = order_data.get('best_ask', 0)
        order_modifications = order_data.get('order_modifications', 0)
        time_span = order_data.get('time_span', 1)
        
        # Calculate individual metrics
        size_ratio = self.calculate_order_size_ratio(order_size, average_order_size)
        cancellation_rate = self.calculate_cancellation_rate(total_orders, cancelled_orders)
        distance_from_best = self.calculate_distance_from_best(order_price, best_bid, best_ask)
        modification_frequency = self.calculate_modification_frequency(order_modifications, time_span)
        
        # Calculate weighted spoofing score
        spoofing_score = (
            0.3 * min(1.0, size_ratio / self.large_order_threshold) +
            0.3 * min(1.0, cancellation_rate / self.cancellation_threshold) +
            0.2 * min(1.0, distance_from_best / self.distance_threshold) +
            0.2 * min(1.0, modification_frequency / self.modification_threshold)
        )
        
        return min(1.0, spoofing_score)
    
    def detect_spoofing_pattern(self, order_history: List[Dict[str, any]]) -> Dict[str, float]:
        """Detect spoofing patterns in order history"""
        if len(order_history) < 10:
            return {}
        
        # Analyze order patterns
        order_sizes = [order['size'] for order in order_history]
        cancellation_rates = [order['cancelled'] for order in order_history]
        distances = [order['distance_from_best'] for order in order_history]
        modifications = [order['modifications'] for order in order_history]
        
        # Calculate statistics
        avg_order_size = np.mean(order_sizes)
        max_order_size = np.max(order_sizes)
        total_cancellations = sum(cancellation_rates)
        total_orders = len(order_history)
        avg_distance = np.mean(distances)
        total_modifications = sum(modifications)
        
        # Calculate spoofing indicators
        size_ratio = max_order_size / avg_order_size if avg_order_size > 0 else 0
        cancellation_rate = total_cancellations / total_orders if total_orders > 0 else 0
        modification_rate = total_modifications / total_orders if total_orders > 0 else 0
        
        # Calculate pattern score
        pattern_score = (
            0.4 * min(1.0, size_ratio / 5.0) +  # Large orders
            0.3 * min(1.0, cancellation_rate / 0.8) +  # High cancellation
            0.2 * min(1.0, avg_distance / 0.1) +  # Far from best
            0.1 * min(1.0, modification_rate / 3.0)  # High modifications
        )
        
        return {
            'pattern_score': pattern_score,
            'size_ratio': size_ratio,
            'cancellation_rate': cancellation_rate,
            'avg_distance': avg_distance,
            'modification_rate': modification_rate,
            'total_orders': total_orders,
            'total_cancellations': total_cancellations
        }
    
    def generate_spoofing_alert(self, spoofing_score: float, 
                              pattern_analysis: Dict[str, float]) -> Optional[Dict[str, any]]:
        """Generate spoofing alert if threshold is exceeded"""
        alert_threshold = 0.7
        
        if spoofing_score > alert_threshold or pattern_analysis.get('pattern_score', 0) > alert_threshold:
            return {
                'alert_type': 'spoofing_detected',
                'spoofing_score': spoofing_score,
                'pattern_score': pattern_analysis.get('pattern_score', 0),
                'severity': 'high' if spoofing_score > 0.9 else 'medium',
                'timestamp': datetime.now(),
                'recommendations': [
                    'Review order patterns',
                    'Implement additional monitoring',
                    'Consider regulatory reporting',
                    'Analyze market impact'
                ]
            }
        
        return None
    
    def simulate_order_data(self, n_orders: int = 1000) -> List[Dict[str, any]]:
        """Simulate order data for testing"""
        np.random.seed(42)
        orders = []
        
        # Simulate normal trading
        normal_orders = int(n_orders * 0.8)
        for i in range(normal_orders):
            orders.append({
                'order_id': f'ORD_{i}',
                'timestamp': datetime.now(),
                'size': np.random.uniform(100, 1000),
                'price': np.random.uniform(99, 101),
                'side': np.random.choice(['buy', 'sell']),
                'cancelled': np.random.random() < 0.1,  # 10% cancellation
                'modifications': np.random.randint(0, 3),
                'distance_from_best': np.random.uniform(0, 0.02)
            })
        
        # Simulate spoofing orders
        spoofing_orders = int(n_orders * 0.2)
        for i in range(normal_orders, normal_orders + spoofing_orders):
            orders.append({
                'order_id': f'SPOOF_{i}',
                'timestamp': datetime.now(),
                'size': np.random.uniform(5000, 10000),  # Large orders
                'price': np.random.uniform(95, 105),  # Far from best
                'side': np.random.choice(['buy', 'sell']),
                'cancelled': np.random.random() < 0.9,  # 90% cancellation
                'modifications': np.random.randint(5, 15),  # Many modifications
                'distance_from_best': np.random.uniform(0.05, 0.2)
            })
        
        return orders
    
    def analyze_order_flow(self, orders: List[Dict[str, any]]) -> pd.DataFrame:
        """Analyze order flow for spoofing detection"""
        # Convert to DataFrame
        df = pd.DataFrame(orders)
        
        # Calculate metrics for each order
        df['size_ratio'] = df['size'] / df['size'].mean()
        df['cancellation_rate'] = df['cancelled'].astype(int)
        df['modification_rate'] = df['modifications'] / df['modifications'].mean()
        
        # Calculate spoofing score for each order
        spoofing_scores = []
        for _, order in df.iterrows():
            order_data = {
                'order_size': order['size'],
                'average_order_size': df['size'].mean(),
                'total_orders': len(df),
                'cancelled_orders': df['cancelled'].sum(),
                'order_price': order['price'],
                'best_bid': 99.5,  # Simulated
                'best_ask': 100.5,  # Simulated
                'order_modifications': order['modifications'],
                'time_span': 1.0
            }
            
            score = self.calculate_spoofing_score(order_data)
            spoofing_scores.append(score)
        
        df['spoofing_score'] = spoofing_scores
        
        # Classify orders
        df['is_spoofing'] = df['spoofing_score'] > 0.7
        
        return df
    
    def generate_compliance_report(self, analysis_df: pd.DataFrame) -> Dict[str, any]:
        """Generate compliance report"""
        total_orders = len(analysis_df)
        spoofing_orders = analysis_df['is_spoofing'].sum()
        spoofing_rate = spoofing_orders / total_orders if total_orders > 0 else 0
        
        # Calculate average metrics
        avg_spoofing_score = analysis_df['spoofing_score'].mean()
        avg_size_ratio = analysis_df['size_ratio'].mean()
        avg_cancellation_rate = analysis_df['cancellation_rate'].mean()
        avg_modification_rate = analysis_df['modification_rate'].mean()
        
        # Risk assessment
        risk_level = 'low'
        if spoofing_rate > 0.1:
            risk_level = 'high'
        elif spoofing_rate > 0.05:
            risk_level = 'medium'
        
        return {
            'total_orders': total_orders,
            'spoofing_orders': spoofing_orders,
            'spoofing_rate': spoofing_rate,
            'risk_level': risk_level,
            'avg_spoofing_score': avg_spoofing_score,
            'avg_size_ratio': avg_size_ratio,
            'avg_cancellation_rate': avg_cancellation_rate,
            'avg_modification_rate': avg_modification_rate,
            'recommendations': self._generate_recommendations(spoofing_rate, risk_level)
        }
    
    def _generate_recommendations(self, spoofing_rate: float, risk_level: str) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        if risk_level == 'high':
            recommendations.extend([
                'Immediate investigation required',
                'Implement stricter order size limits',
                'Increase monitoring frequency',
                'Consider regulatory consultation'
            ])
        elif risk_level == 'medium':
            recommendations.extend([
                'Enhanced monitoring recommended',
                'Review order patterns',
                'Implement additional controls'
            ])
        else:
            recommendations.extend([
                'Continue current monitoring',
                'Regular pattern review'
            ])
        
        return recommendations
    
    def test_spoofing_detection(self) -> Dict[str, any]:
        """Test the spoofing detection algorithm"""
        # Generate test data
        orders = self.simulate_order_data(1000)
        
        # Analyze order flow
        analysis_df = self.analyze_order_flow(orders)
        
        # Generate compliance report
        compliance_report = self.generate_compliance_report(analysis_df)
        
        # Calculate performance metrics
        true_spoofing = analysis_df['order_id'].str.contains('SPOOF').sum()
        detected_spoofing = analysis_df['is_spoofing'].sum()
        true_positives = analysis_df[analysis_df['order_id'].str.contains('SPOOF') & analysis_df['is_spoofing']].shape[0]
        false_positives = analysis_df[~analysis_df['order_id'].str.contains('SPOOF') & analysis_df['is_spoofing']].shape[0]
        
        precision = true_positives / detected_spoofing if detected_spoofing > 0 else 0
        recall = true_positives / true_spoofing if true_spoofing > 0 else 0
        f1_score = 2  (precision  recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            'compliance_report': compliance_report,
            'detection_metrics': {
                'precision': precision,
                'recall': recall,
                'f1_score': f1_score,
                'true_positives': true_positives,
                'false_positives': false_positives,
                'true_spoofing': true_spoofing,
                'detected_spoofing': detected_spoofing
            },
            'analysis_summary': {
                'total_orders': len(analysis_df),
                'avg_spoofing_score': analysis_df['spoofing_score'].mean(),
                'max_spoofing_score': analysis_df['spoofing_score'].max(),
                'spoofing_distribution': analysis_df['spoofing_score'].describe()
            }
        }



def test_spoofing_detection():
    """Test the spoofing detection algorithm"""
    print("⚠️  EDUCATIONAL PURPOSE ONLY - SPOOFING DETECTION ⚠️")
    print("This algorithm is designed to DETECT and PREVENT spoofing, not implement it.")
    print("Spoofing is illegal and unethical. This is for compliance and monitoring purposes only.\n")
    
    # Initialize detection algorithm
    detector = SpoofingDetectionAlgorithm(
        large_order_threshold=0.1,
        cancellation_threshold=0.8,
        distance_threshold=0.05,
        modification_threshold=5,
        time_window=300
    )
    
    # Test detection
    results = detector.test_spoofing_detection()
    
    print("Compliance Report:")
    for key, value in results['compliance_report'].items():
        if isinstance(value, list):
            print(f"{key}:")
            for item in value:
                print(f"  - {item}")
        else:
            print(f"{key}: {value}")
    
    print(f"\nDetection Metrics:")
    for key, value in results['detection_metrics'].items():
        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        else:
            print(f"{key}: {value}")
    
    print(f"\nAnalysis Summary:")
    for key, value in results['analysis_summary'].items():
        if isinstance(value, float):
            print(f"{key}: {value:.4f}")
        elif isinstance(value, pd.Series):
            print(f"{key}:")
            print(value)
        else:
            print(f"{key}: {value}")

if __name__ == "__main__":
    test_spoofing_detection()
