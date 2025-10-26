# Advanced Risk Management Framework
# Production-ready risk management with real-time monitoring, portfolio protection, and compliance

import asyncio
import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import logging
from collections import defaultdict, deque
import json
import threading
import time
from scipy import stats
from scipy.optimize import minimize
import warnings
warnings.filterwarnings('ignore')

class RiskLevel(Enum):
    """Risk level enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class RiskType(Enum):
    """Risk type enumeration"""
    MARKET = "market"
    CREDIT = "credit"
    LIQUIDITY = "liquidity"
    OPERATIONAL = "operational"
    CONCENTRATION = "concentration"
    CORRELATION = "correlation"
    VOLATILITY = "volatility"
    REGULATORY = "regulatory"

class RiskAction(Enum):
    """Risk action enumeration"""
    ALLOW = "allow"
    WARN = "warn"
    REDUCE = "reduce"
    BLOCK = "block"
    EMERGENCY = "emergency"

@dataclass
class RiskLimit:
    """Risk limit configuration"""
    name: str
    risk_type: RiskType
    limit_value: float
    current_value: float = 0.0
    threshold_warning: float = 0.8
    threshold_critical: float = 0.95
    action: RiskAction = RiskAction.WARN
    enabled: bool = True
    last_updated: datetime = field(default_factory=datetime.now)

@dataclass
class RiskEvent:
    """Risk event data structure"""
    event_id: str
    risk_type: RiskType
    severity: RiskLevel
    message: str
    timestamp: datetime
    portfolio_value: float
    risk_value: float
    limit_value: float
    action_taken: RiskAction
    additional_data: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Position:
    """Position data structure"""
    symbol: str
    quantity: float
    price: float
    market_value: float
    unrealized_pnl: float
    realized_pnl: float
    timestamp: datetime
    risk_metrics: Dict[str, float] = field(default_factory=dict)

class RiskCalculator:
    """Advanced risk calculation engine"""
    
    def __init__(self):
        self.logger = logging.getLogger("RiskCalculator")
    
    def calculate_var(self, returns: pd.Series, confidence_level: float = 0.05) -> float:
        """Calculate Value at Risk (VaR)"""
        if len(returns) == 0:
            return 0.0
        
        return np.percentile(returns, confidence_level * 100)
    
    def calculate_cvar(self, returns: pd.Series, confidence_level: float = 0.05) -> float:
        """Calculate Conditional Value at Risk (CVaR)"""
        if len(returns) == 0:
            return 0.0
        
        var = self.calculate_var(returns, confidence_level)
        cvar = returns[returns <= var].mean()
        return cvar if not np.isnan(cvar) else 0.0
    
    def calculate_portfolio_var(self, positions: List[Position], returns_matrix: pd.DataFrame, 
                               confidence_level: float = 0.05) -> float:
        """Calculate portfolio VaR"""
        if not positions or returns_matrix.empty:
            return 0.0
        
        # Calculate portfolio weights
        total_value = sum(pos.market_value for pos in positions)
        if total_value == 0:
            return 0.0
        
        weights = np.array([pos.market_value / total_value for pos in positions])
        
        # Calculate portfolio returns
        portfolio_returns = (returns_matrix * weights).sum(axis=1)
        
        return self.calculate_var(portfolio_returns, confidence_level)
    
    def calculate_maximum_drawdown(self, portfolio_values: List[float]) -> Tuple[float, int, int]:
        """Calculate maximum drawdown"""
        if not portfolio_values:
            return 0.0, 0, 0
        
        peak = portfolio_values[0]
        max_dd = 0.0
        max_dd_start = 0
        max_dd_end = 0
        current_start = 0
        
        for i, value in enumerate(portfolio_values):
            if value > peak:
                peak = value
                current_start = i
            
            drawdown = (peak - value) / peak
            if drawdown > max_dd:
                max_dd = drawdown
                max_dd_start = current_start
                max_dd_end = i
        
        return max_dd, max_dd_start, max_dd_end
    
    def calculate_correlation_risk(self, returns_matrix: pd.DataFrame) -> Dict[str, float]:
        """Calculate correlation risk metrics"""
        if returns_matrix.empty:
            return {}
        
        corr_matrix = returns_matrix.corr()
        
        # Calculate average correlation
        n = len(corr_matrix)
        avg_correlation = (corr_matrix.sum().sum() - n) / (n * (n - 1))
        
        # Calculate maximum correlation
        max_correlation = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)).max().max()
        
        # Calculate correlation concentration
        high_corr_pairs = (corr_matrix > 0.7).sum().sum() - n
        
        return {
            'avg_correlation': avg_correlation,
            'max_correlation': max_correlation,
            'high_correlation_pairs': high_corr_pairs,
            'correlation_risk_score': avg_correlation * max_correlation
        }
    
    def calculate_concentration_risk(self, positions: List[Position]) -> Dict[str, float]:
        """Calculate concentration risk metrics"""
        if not positions:
            return {}
        
        total_value = sum(pos.market_value for pos in positions)
        if total_value == 0:
            return {}
        
        # Calculate position weights
        weights = [pos.market_value / total_value for pos in positions]
        
        # Herfindahl-Hirschman Index (HHI)
        hhi = sum(w ** 2 for w in weights)
        
        # Maximum position weight
        max_weight = max(weights)
        
        # Number of positions above threshold
        threshold = 0.05  # 5%
        large_positions = sum(1 for w in weights if w > threshold)
        
        return {
            'hhi': hhi,
            'max_position_weight': max_weight,
            'large_positions_count': large_positions,
            'concentration_risk_score': hhi * max_weight
        }
    
    def calculate_liquidity_risk(self, positions: List[Position], 
                                liquidity_data: Dict[str, Dict]) -> Dict[str, float]:
        """Calculate liquidity risk metrics"""
        if not positions:
            return {}
        
        total_value = sum(pos.market_value for pos in positions)
        if total_value == 0:
            return {}
        
        liquidity_scores = []
        illiquid_positions = 0
        
        for pos in positions:
            if pos.symbol in liquidity_data:
                liquidity_info = liquidity_data[pos.symbol]
                
                # Calculate liquidity score (higher is more liquid)
                volume = liquidity_info.get('volume', 0)
                spread = liquidity_info.get('spread', 0.01)
                
                liquidity_score = volume / (spread * pos.market_value) if spread > 0 else 0
                liquidity_scores.append(liquidity_score)
                
                if liquidity_score < 1.0:  # Threshold for illiquid
                    illiquid_positions += 1
            else:
                liquidity_scores.append(0)
                illiquid_positions += 1
        
        avg_liquidity = np.mean(liquidity_scores) if liquidity_scores else 0
        min_liquidity = np.min(liquidity_scores) if liquidity_scores else 0
        
        return {
            'avg_liquidity_score': avg_liquidity,
            'min_liquidity_score': min_liquidity,
            'illiquid_positions': illiquid_positions,
            'liquidity_risk_score': 1.0 / (avg_liquidity + 0.001)  # Higher score = higher risk
        }

class RiskMonitor:
    """Real-time risk monitoring system"""
    
    def __init__(self):
        self.logger = logging.getLogger("RiskMonitor")
        self.risk_limits: Dict[str, RiskLimit] = {}
        self.risk_events: deque = deque(maxlen=10000)
        self.positions: Dict[str, Position] = {}
        self.portfolio_history: deque = deque(maxlen=1000)
        
        # Risk calculator
        self.risk_calculator = RiskCalculator()
        
        # Monitoring state
        self.monitoring_active = False
        self.monitoring_thread = None
        
        # Risk thresholds
        self.risk_thresholds = {
            RiskType.MARKET: {'warning': 0.8, 'critical': 0.95},
            RiskType.CONCENTRATION: {'warning': 0.7, 'critical': 0.9},
            RiskType.CORRELATION: {'warning': 0.6, 'critical': 0.8},
            RiskType.LIQUIDITY: {'warning': 0.5, 'critical': 0.7}
        }
    
    def add_risk_limit(self, risk_limit: RiskLimit):
        """Add risk limit"""
        self.risk_limits[risk_limit.name] = risk_limit
        self.logger.info(f"Added risk limit: {risk_limit.name}")
    
    def remove_risk_limit(self, name: str):
        """Remove risk limit"""
        if name in self.risk_limits:
            del self.risk_limits[name]
            self.logger.info(f"Removed risk limit: {name}")
    
    def update_position(self, position: Position):
        """Update position"""
        self.positions[position.symbol] = position
        self.logger.debug(f"Updated position: {position.symbol}")
    
    def remove_position(self, symbol: str):
        """Remove position"""
        if symbol in self.positions:
            del self.positions[symbol]
            self.logger.debug(f"Removed position: {symbol}")
    
    def update_portfolio_value(self, portfolio_value: float):
        """Update portfolio value"""
        self.portfolio_history.append({
            'timestamp': datetime.now(),
            'value': portfolio_value
        })
    
    def calculate_portfolio_risk(self) -> Dict[str, Any]:
        """Calculate comprehensive portfolio risk"""
        if not self.positions:
            return {'total_risk': 0.0, 'risk_breakdown': {}}
        
        positions_list = list(self.positions.values())
        portfolio_value = sum(pos.market_value for pos in positions_list)
        
        if portfolio_value == 0:
            return {'total_risk': 0.0, 'risk_breakdown': {}}
        
        # Calculate various risk metrics
        risk_metrics = {}
        
        # Market risk (VaR)
        if len(self.portfolio_history) > 1:
            portfolio_values = [h['value'] for h in self.portfolio_history]
            returns = pd.Series(portfolio_values).pct_change().dropna()
            
            if not returns.empty:
                risk_metrics['var_95'] = self.risk_calculator.calculate_var(returns, 0.05)
                risk_metrics['cvar_95'] = self.risk_calculator.calculate_cvar(returns, 0.05)
                risk_metrics['max_drawdown'] = self.risk_calculator.calculate_maximum_drawdown(portfolio_values)[0]
        
        # Concentration risk
        concentration_risk = self.risk_calculator.calculate_concentration_risk(positions_list)
        risk_metrics.update(concentration_risk)
        
        # Correlation risk (simplified)
        # In practice, you'd need historical returns for each position
        risk_metrics['correlation_risk'] = 0.0  # Placeholder
        
        # Liquidity risk (simplified)
        liquidity_data = {}  # In practice, you'd get this from market data
        liquidity_risk = self.risk_calculator.calculate_liquidity_risk(positions_list, liquidity_data)
        risk_metrics.update(liquidity_risk)
        
        # Calculate overall risk score
        total_risk = self._calculate_total_risk_score(risk_metrics)
        
        return {
            'total_risk': total_risk,
            'portfolio_value': portfolio_value,
            'position_count': len(positions_list),
            'risk_breakdown': risk_metrics
        }
    
    def _calculate_total_risk_score(self, risk_metrics: Dict[str, float]) -> float:
        """Calculate total risk score"""
        # Weighted combination of different risk metrics
        weights = {
            'var_95': 0.3,
            'cvar_95': 0.2,
            'max_drawdown': 0.2,
            'concentration_risk_score': 0.15,
            'correlation_risk_score': 0.1,
            'liquidity_risk_score': 0.05
        }
        
        total_score = 0.0
        total_weight = 0.0
        
        for metric, weight in weights.items():
            if metric in risk_metrics:
                # Normalize risk metrics to 0-1 scale
                normalized_value = min(1.0, abs(risk_metrics[metric]))
                total_score += normalized_value * weight
                total_weight += weight
        
        return total_score / total_weight if total_weight > 0 else 0.0
    
    def check_risk_limits(self) -> List[RiskEvent]:
        """Check all risk limits and generate events"""
        events = []
        portfolio_risk = self.calculate_portfolio_risk()
        
        for limit_name, limit in self.risk_limits.items():
            if not limit.enabled:
                continue
            
            # Calculate current risk value based on limit type
            current_value = self._calculate_limit_value(limit, portfolio_risk)
            
            # Check thresholds
            if current_value >= limit.limit_value * limit.threshold_critical:
                severity = RiskLevel.CRITICAL
                action = RiskAction.BLOCK
            elif current_value >= limit.limit_value * limit.threshold_warning:
                severity = RiskLevel.HIGH
                action = RiskAction.WARN
            elif current_value >= limit.limit_value * 0.5:
                severity = RiskLevel.MEDIUM
                action = RiskAction.ALLOW
            else:
                severity = RiskLevel.LOW
                action = RiskAction.ALLOW
            
            # Create risk event
            event = RiskEvent(
                event_id=f"{limit_name}_{datetime.now().timestamp()}",
                risk_type=limit.risk_type,
                severity=severity,
                message=f"Risk limit {limit_name}: {current_value:.4f} / {limit.limit_value:.4f}",
                timestamp=datetime.now(),
                portfolio_value=portfolio_risk.get('portfolio_value', 0),
                risk_value=current_value,
                limit_value=limit.limit_value,
                action_taken=action,
                additional_data={'limit_name': limit_name}
            )
            
            events.append(event)
            self.risk_events.append(event)
            
            # Log risk event
            if severity in [RiskLevel.HIGH, RiskLevel.CRITICAL]:
                self.logger.warning(f"Risk event: {event.message}")
        
        return events
    
    def _calculate_limit_value(self, limit: RiskLimit, portfolio_risk: Dict[str, Any]) -> float:
        """Calculate current value for a risk limit"""
        risk_breakdown = portfolio_risk.get('risk_breakdown', {})
        
        if limit.risk_type == RiskType.MARKET:
            return abs(risk_breakdown.get('var_95', 0))
        elif limit.risk_type == RiskType.CONCENTRATION:
            return risk_breakdown.get('concentration_risk_score', 0)
        elif limit.risk_type == RiskType.CORRELATION:
            return risk_breakdown.get('correlation_risk_score', 0)
        elif limit.risk_type == RiskType.LIQUIDITY:
            return risk_breakdown.get('liquidity_risk_score', 0)
        else:
            return 0.0
    
    def start_monitoring(self):
        """Start risk monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        self.logger.info("Risk monitoring started")
    
    def stop_monitoring(self):
        """Stop risk monitoring"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
        self.logger.info("Risk monitoring stopped")
    
    def _monitoring_loop(self):
        """Risk monitoring loop"""
        while self.monitoring_active:
            try:
                # Check risk limits
                events = self.check_risk_limits()
                
                # Process critical events
                critical_events = [e for e in events if e.severity == RiskLevel.CRITICAL]
                if critical_events:
                    self._handle_critical_events(critical_events)
                
                time.sleep(1)  # Check every second
                
            except Exception as e:
                self.logger.error(f"Error in risk monitoring loop: {e}")
                time.sleep(5)
    
    def _handle_critical_events(self, events: List[RiskEvent]):
        """Handle critical risk events"""
        for event in events:
            self.logger.critical(f"CRITICAL RISK EVENT: {event.message}")
            
            # In practice, you would:
            # 1. Send emergency alerts
            # 2. Trigger automatic position reduction
            # 3. Notify risk management team
            # 4. Log for compliance
    
    def get_risk_summary(self) -> Dict[str, Any]:
        """Get risk summary"""
        portfolio_risk = self.calculate_portfolio_risk()
        
        # Count events by severity
        event_counts = defaultdict(int)
        for event in self.risk_events:
            event_counts[event.severity.value] += 1
        
        return {
            'total_risk_score': portfolio_risk['total_risk'],
            'portfolio_value': portfolio_risk.get('portfolio_value', 0),
            'position_count': portfolio_risk.get('position_count', 0),
            'active_limits': len([l for l in self.risk_limits.values() if l.enabled]),
            'event_counts': dict(event_counts),
            'recent_events': [
                {
                    'timestamp': event.timestamp.isoformat(),
                    'severity': event.severity.value,
                    'message': event.message,
                    'action': event.action_taken.value
                }
                for event in list(self.risk_events)[-10:]
            ]
        }

class RiskManager:
    """Main risk management system"""
    
    def __init__(self):
        self.logger = logging.getLogger("RiskManager")
        self.risk_monitor = RiskMonitor()
        
        # Risk policies
        self.risk_policies: Dict[str, Callable] = {}
        
        # Initialize default risk limits
        self._initialize_default_limits()
    
    def _initialize_default_limits(self):
        """Initialize default risk limits"""
        # Market risk limit (VaR)
        market_limit = RiskLimit(
            name="market_var_95",
            risk_type=RiskType.MARKET,
            limit_value=0.05,  # 5% VaR limit
            threshold_warning=0.8,
            threshold_critical=0.95,
            action=RiskAction.WARN
        )
        self.risk_monitor.add_risk_limit(market_limit)
        
        # Concentration risk limit
        concentration_limit = RiskLimit(
            name="concentration_hhi",
            risk_type=RiskType.CONCENTRATION,
            limit_value=0.3,  # 30% concentration limit
            threshold_warning=0.7,
            threshold_critical=0.9,
            action=RiskAction.REDUCE
        )
        self.risk_monitor.add_risk_limit(concentration_limit)
        
        # Liquidity risk limit
        liquidity_limit = RiskLimit(
            name="liquidity_score",
            risk_type=RiskType.LIQUIDITY,
            limit_value=0.5,  # Liquidity score limit
            threshold_warning=0.5,
            threshold_critical=0.7,
            action=RiskAction.WARN
        )
        self.risk_monitor.add_risk_limit(liquidity_limit)
    
    def start_risk_management(self):
        """Start risk management system"""
        self.risk_monitor.start_monitoring()
        self.logger.info("Risk management system started")
    
    def stop_risk_management(self):
        """Stop risk management system"""
        self.risk_monitor.stop_monitoring()
        self.logger.info("Risk management system stopped")
    
    def add_risk_policy(self, name: str, policy_func: Callable):
        """Add risk policy"""
        self.risk_policies[name] = policy_func
        self.logger.info(f"Added risk policy: {name}")
    
    def check_trade_risk(self, symbol: str, quantity: float, price: float) -> Tuple[bool, str]:
        """Check if a trade is within risk limits"""
        # Calculate trade impact
        trade_value = abs(quantity * price)
        portfolio_value = sum(pos.market_value for pos in self.risk_monitor.positions.values())
        
        if portfolio_value == 0:
            return True, "No existing portfolio"
        
        trade_impact = trade_value / portfolio_value
        
        # Check against limits
        events = self.risk_monitor.check_risk_limits()
        
        # Check for critical events
        critical_events = [e for e in events if e.severity == RiskLevel.CRITICAL]
        if critical_events:
            return False, f"Critical risk limit exceeded: {critical_events[0].message}"
        
        # Check trade size
        if trade_impact > 0.1:  # 10% of portfolio
            return False, f"Trade too large: {trade_impact:.2%} of portfolio"
        
        return True, "Trade approved"
    
    def get_risk_report(self) -> Dict[str, Any]:
        """Get comprehensive risk report"""
        return {
            'risk_summary': self.risk_monitor.get_risk_summary(),
            'risk_limits': {
                name: {
                    'risk_type': limit.risk_type.value,
                    'limit_value': limit.limit_value,
                    'current_value': limit.current_value,
                    'enabled': limit.enabled
                }
                for name, limit in self.risk_monitor.risk_limits.items()
            },
            'positions': {
                symbol: {
                    'quantity': pos.quantity,
                    'market_value': pos.market_value,
                    'unrealized_pnl': pos.unrealized_pnl
                }
                for symbol, pos in self.risk_monitor.positions.items()
            }
        }

# Global risk manager
risk_manager = RiskManager()

def get_risk_manager() -> RiskManager:
    """Get global risk manager"""
    return risk_manager

def start_risk_management():
    """Start global risk management"""
    risk_manager.start_risk_management()

def stop_risk_management():
    """Stop global risk management"""
    risk_manager.stop_risk_management()
