# Enhanced Strategy Framework
# Production-ready strategy base classes with advanced features, error handling, and performance optimization

import numpy as np
import pandas as pd
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Union, Tuple, Callable
import logging
import time
import threading
from datetime import datetime, timedelta
from enum import Enum
import json
import pickle
from pathlib import Path
import warnings
import asyncio
from concurrent.futures import ThreadPoolExecutor
import queue
from collections import defaultdict, deque

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

warnings.filterwarnings('ignore')

class StrategyStatus(Enum):
    """Strategy execution status"""
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    STOPPED = "STOPPED"
    ERROR = "ERROR"
    COMPLETED = "COMPLETED"

class SignalType(Enum):
    """Trading signal types"""
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"
    CLOSE_LONG = "CLOSE_LONG"
    CLOSE_SHORT = "CLOSE_SHORT"
    REVERSE = "REVERSE"

class OrderType(Enum):
    """Order types"""
    MARKET = "MARKET"
    LIMIT = "LIMIT"
    STOP = "STOP"
    STOP_LIMIT = "STOP_LIMIT"
    TRAILING_STOP = "TRAILING_STOP"

@dataclass
class TradingSignal:
    """Enhanced trading signal with comprehensive metadata"""
    signal_type: SignalType
    symbol: str
    timestamp: datetime
    price: Optional[float] = None
    quantity: Optional[float] = None
    confidence: float = 1.0
    strength: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    strategy_name: str = ""
    signal_id: str = ""
    order_type: OrderType = OrderType.MARKET
    stop_price: Optional[float] = None
    limit_price: Optional[float] = None
    time_in_force: str = "GTC"  # Good Till Cancelled
    tags: List[str] = field(default_factory=list)

@dataclass
class StrategyMetrics:
    """Comprehensive strategy performance metrics"""
    # Basic metrics
    total_return: float = 0.0
    annualized_return: float = 0.0
    volatility: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    max_drawdown: float = 0.0
    
    # Advanced metrics
    information_ratio: float = 0.0
    omega_ratio: float = 0.0
    sterling_ratio: float = 0.0
    var_95: float = 0.0
    cvar_95: float = 0.0
    
    # Trading metrics
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    profit_factor: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    largest_win: float = 0.0
    largest_loss: float = 0.0
    
    # Risk metrics
    beta: float = 0.0
    alpha: float = 0.0
    tracking_error: float = 0.0
    downside_deviation: float = 0.0
    
    # Performance attribution
    factor_exposure: Dict[str, float] = field(default_factory=dict)
    sector_exposure: Dict[str, float] = field(default_factory=dict)
    country_exposure: Dict[str, float] = field(default_factory=dict)
    
    # Operational metrics
    execution_time: float = 0.0
    memory_usage: float = 0.0
    cpu_usage: float = 0.0
    error_count: int = 0
    error_rate: float = 0.0

@dataclass
class StrategyConfig:
    """Strategy configuration with validation"""
    name: str
    description: str = ""
    version: str = "1.0.0"
    
    # Trading parameters
    symbols: List[str] = field(default_factory=list)
    timeframe: str = "1d"
    initial_capital: float = 100000.0
    max_position_size: float = 0.1  # 10% of portfolio
    max_leverage: float = 1.0
    
    # Risk management
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    max_drawdown_limit: float = 0.2  # 20%
    var_limit: float = 0.05  # 5% VaR
    
    # Strategy-specific parameters
    parameters: Dict[str, Any] = field(default_factory=dict)
    
    # Performance settings
    enable_shorting: bool = False
    enable_leverage: bool = False
    transaction_costs: float = 0.001  # 0.1%
    
    # Advanced settings
    enable_optimization: bool = True
    optimization_method: str = "bayesian"
    optimization_params: Dict[str, Any] = field(default_factory=dict)
    
    # Monitoring and alerting
    enable_alerts: bool = True
    alert_thresholds: Dict[str, float] = field(default_factory=dict)
    
    def validate(self) -> bool:
        """Validate strategy configuration"""
        if not self.name:
            raise ValueError("Strategy name is required")
        
        if self.initial_capital <= 0:
            raise ValueError("Initial capital must be positive")
        
        if self.max_position_size <= 0 or self.max_position_size > 1:
            raise ValueError("Max position size must be between 0 and 1")
        
        if self.max_leverage < 1:
            raise ValueError("Max leverage must be at least 1")
        
        if self.max_drawdown_limit <= 0 or self.max_drawdown_limit > 1:
            raise ValueError("Max drawdown limit must be between 0 and 1")
        
        return True

class EnhancedStrategyBase(ABC):
    """
    Enhanced base strategy class with comprehensive features:
    - Advanced error handling and recovery
    - Performance monitoring and optimization
    - Risk management and position sizing
    - Signal generation and validation
    - Backtesting and live trading support
    - Real-time monitoring and alerting
    """
    
    def __init__(self, config: StrategyConfig):
        self.config = config
        self.config.validate()
        
        # Initialize logging
        self.logger = get_logger(f"Strategy_{self.config.name}")
        
        # Strategy state
        self.status = StrategyStatus.INITIALIZING
        self.start_time = None
        self.last_update = None
        
        # Performance tracking
        self.metrics = StrategyMetrics()
        self.performance_history = deque(maxlen=10000)
        self.signal_history = deque(maxlen=10000)
        self.trade_history = deque(maxlen=10000)
        
        # Risk management
        self.current_positions = {}
        self.portfolio_value = self.config.initial_capital
        self.cash_balance = self.config.initial_capital
        self.unrealized_pnl = 0.0
        self.realized_pnl = 0.0
        
        # Signal processing
        self.signal_queue = queue.Queue()
        self.signal_processor = None
        
        # Optimization
        self.optimization_results = {}
        self.parameter_history = deque(maxlen=1000)
        
        # Monitoring and alerting
        self.alert_callbacks = []
        self.monitoring_thread = None
        self.monitoring_active = False
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Initialize strategy-specific components
        self._initialize_strategy()
        
        self.logger.info(f"Strategy {self.config.name} initialized successfully")
    
    def _initialize_strategy(self):
        """Initialize strategy-specific components"""
        try:
            self.initialize()
            self.status = StrategyStatus.RUNNING
            self.start_time = datetime.now()
            self.logger.info(f"Strategy {self.config.name} initialized successfully")
        except Exception as e:
            self.status = StrategyStatus.ERROR
            self.logger.error(f"Failed to initialize strategy {self.config.name}: {e}")
            raise
    
    @abstractmethod
    def initialize(self):
        """Initialize strategy-specific components"""
        pass
    
    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> List[TradingSignal]:
        """Generate trading signals based on market data"""
        pass
    
    @abstractmethod
    def calculate_position_size(self, signal: TradingSignal, current_price: float) -> float:
        """Calculate position size for a given signal"""
        pass
    
    def process_data(self, data: pd.DataFrame) -> List[TradingSignal]:
        """Process market data and generate signals with enhanced error handling"""
        try:
            with self.lock:
                if self.status != StrategyStatus.RUNNING:
                    return []
                
                # Validate input data
                if data.empty:
                    self.logger.warning("Received empty data")
                    return []
                
                # Update last update time
                self.last_update = datetime.now()
                
                # Generate signals
                signals = self.generate_signals(data)
                
                # Validate and process signals
                validated_signals = []
                for signal in signals:
                    if self._validate_signal(signal):
                        validated_signals.append(signal)
                        self.signal_history.append(signal)
                    else:
                        self.logger.warning(f"Invalid signal rejected: {signal}")
                
                # Process signals
                if validated_signals:
                    self._process_signals(validated_signals)
                
                # Update performance metrics
                self._update_performance_metrics()
                
                return validated_signals
                
        except Exception as e:
            self.logger.error(f"Error processing data: {e}")
            self._handle_error(e)
            return []
    
    def _validate_signal(self, signal: TradingSignal) -> bool:
        """Validate trading signal"""
        try:
            # Basic validation
            if not signal.symbol:
                return False
            
            if signal.confidence < 0 or signal.confidence > 1:
                return False
            
            if signal.strength < 0 or signal.strength > 1:
                return False
            
            # Symbol validation
            if signal.symbol not in self.config.symbols:
                self.logger.warning(f"Signal for unknown symbol: {signal.symbol}")
                return False
            
            # Price validation
            if signal.price is not None and signal.price <= 0:
                return False
            
            # Quantity validation
            if signal.quantity is not None and signal.quantity <= 0:
                return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error validating signal: {e}")
            return False
    
    def _process_signals(self, signals: List[TradingSignal]):
        """Process validated signals"""
        try:
            for signal in signals:
                # Calculate position size
                position_size = self.calculate_position_size(signal, signal.price or 0)
                
                # Apply risk management
                if self._check_risk_limits(signal, position_size):
                    # Execute signal
                    self._execute_signal(signal, position_size)
                else:
                    self.logger.warning(f"Signal rejected due to risk limits: {signal}")
                    
        except Exception as e:
            self.logger.error(f"Error processing signals: {e}")
            self._handle_error(e)
    
    def _check_risk_limits(self, signal: TradingSignal, position_size: float) -> bool:
        """Check risk management limits"""
        try:
            # Position size limits
            max_position_value = self.portfolio_value * self.config.max_position_size
            if abs(position_size * (signal.price or 0)) > max_position_value:
                self.logger.warning(f"Position size exceeds limit: {position_size}")
                return False
            
            # Drawdown limits
            if self.metrics.max_drawdown > self.config.max_drawdown_limit:
                self.logger.warning(f"Max drawdown limit exceeded: {self.metrics.max_drawdown}")
                return False
            
            # VaR limits
            if self.metrics.var_95 > self.config.var_limit:
                self.logger.warning(f"VaR limit exceeded: {self.metrics.var_95}")
                return False
            
            # Leverage limits
            if self.config.max_leverage > 1.0:
                current_leverage = self._calculate_current_leverage()
                if current_leverage > self.config.max_leverage:
                    self.logger.warning(f"Leverage limit exceeded: {current_leverage}")
                    return False
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error checking risk limits: {e}")
            return False
    
    def _execute_signal(self, signal: TradingSignal, position_size: float):
        """Execute trading signal"""
        try:
            # Update positions
            if signal.symbol not in self.current_positions:
                self.current_positions[signal.symbol] = 0.0
            
            # Calculate new position
            current_position = self.current_positions[signal.symbol]
            
            if signal.signal_type == SignalType.BUY:
                new_position = current_position + position_size
            elif signal.signal_type == SignalType.SELL:
                new_position = current_position - position_size
            elif signal.signal_type == SignalType.CLOSE_LONG:
                new_position = 0.0 if current_position > 0 else current_position
            elif signal.signal_type == SignalType.CLOSE_SHORT:
                new_position = 0.0 if current_position < 0 else current_position
            elif signal.signal_type == SignalType.REVERSE:
                new_position = -current_position
            else:
                new_position = current_position
            
            # Update position
            self.current_positions[signal.symbol] = new_position
            
            # Log trade
            trade_data = {
                'timestamp': signal.timestamp,
                'symbol': signal.symbol,
                'action': signal.signal_type.value,
                'quantity': position_size,
                'price': signal.price,
                'position': new_position,
                'confidence': signal.confidence,
                'strength': signal.strength
            }
            
            self.trade_history.append(trade_data)
            self.logger.log_trade(trade_data)
            
        except Exception as e:
            self.logger.error(f"Error executing signal: {e}")
            self._handle_error(e)
    
    def _calculate_current_leverage(self) -> float:
        """Calculate current portfolio leverage"""
        try:
            total_position_value = sum(
                abs(position * self._get_current_price(symbol))
                for symbol, position in self.current_positions.items()
            )
            
            if self.portfolio_value > 0:
                return total_position_value / self.portfolio_value
            else:
                return 0.0
                
        except Exception as e:
            self.logger.error(f"Error calculating leverage: {e}")
            return 0.0
    
    def _get_current_price(self, symbol: str) -> float:
        """Get current price for symbol (placeholder)"""
        # This should be implemented based on your data source
        return 100.0  # Placeholder
    
    def _update_performance_metrics(self):
        """Update strategy performance metrics"""
        try:
            # Calculate portfolio value
            self.portfolio_value = self.cash_balance + self.unrealized_pnl
            
            # Calculate returns
            if self.start_time:
                time_elapsed = (datetime.now() - self.start_time).days / 365.25
                if time_elapsed > 0:
                    self.metrics.annualized_return = (self.portfolio_value / self.config.initial_capital - 1) / time_elapsed
            
            # Calculate trade metrics
            if self.trade_history:
                trades = list(self.trade_history)
                self.metrics.total_trades = len(trades)
                
                # Calculate win/loss metrics
                profitable_trades = [t for t in trades if t.get('pnl', 0) > 0]
                losing_trades = [t for t in trades if t.get('pnl', 0) < 0]
                
                self.metrics.winning_trades = len(profitable_trades)
                self.metrics.losing_trades = len(losing_trades)
                self.metrics.win_rate = self.metrics.winning_trades / self.metrics.total_trades if self.metrics.total_trades > 0 else 0
            
            # Store performance snapshot
            performance_snapshot = {
                'timestamp': datetime.now(),
                'portfolio_value': self.portfolio_value,
                'cash_balance': self.cash_balance,
                'unrealized_pnl': self.unrealized_pnl,
                'realized_pnl': self.realized_pnl,
                'metrics': self.metrics.__dict__.copy()
            }
            
            self.performance_history.append(performance_snapshot)
            
        except Exception as e:
            self.logger.error(f"Error updating performance metrics: {e}")
    
    def _handle_error(self, error: Exception):
        """Handle strategy errors with recovery mechanisms"""
        try:
            self.logger.error(f"Strategy error: {error}")
            
            # Increment error count
            self.metrics.error_count += 1
            
            # Check if error rate exceeds threshold
            if self.metrics.error_count > 10:  # Configurable threshold
                self.logger.critical("Error count exceeded threshold, stopping strategy")
                self.stop()
            
            # Attempt recovery
            self._attempt_recovery(error)
            
        except Exception as recovery_error:
            self.logger.critical(f"Recovery failed: {recovery_error}")
            self.status = StrategyStatus.ERROR
    
    def _attempt_recovery(self, error: Exception):
        """Attempt to recover from errors"""
        try:
            # Reset positions if needed
            if "position" in str(error).lower():
                self.logger.warning("Resetting positions due to error")
                self.current_positions.clear()
            
            # Reset signal queue if needed
            if "signal" in str(error).lower():
                self.logger.warning("Clearing signal queue due to error")
                while not self.signal_queue.empty():
                    try:
                        self.signal_queue.get_nowait()
                    except queue.Empty:
                        break
            
            # Log recovery attempt
            self.logger.info("Recovery attempt completed")
            
        except Exception as e:
            self.logger.error(f"Recovery attempt failed: {e}")
    
    def start_monitoring(self):
        """Start real-time monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_thread = threading.Thread(target=self._monitoring_loop, daemon=True)
        self.monitoring_thread.start()
        self.logger.info("Strategy monitoring started")
    
    def stop_monitoring(self):
        """Stop real-time monitoring"""
        self.monitoring_active = False
        if self.monitoring_thread:
            self.monitoring_thread.join(timeout=5)
        self.logger.info("Strategy monitoring stopped")
    
    def _monitoring_loop(self):
        """Real-time monitoring loop"""
        while self.monitoring_active:
            try:
                # Check performance thresholds
                self._check_performance_alerts()
                
                # Check risk limits
                self._check_risk_alerts()
                
                # Update metrics
                self._update_performance_metrics()
                
                # Sleep for monitoring interval
                time.sleep(60)  # Monitor every minute
                
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
                time.sleep(60)
    
    def _check_performance_alerts(self):
        """Check performance-based alerts"""
        try:
            # Drawdown alert
            if self.metrics.max_drawdown > self.config.max_drawdown_limit * 0.8:  # 80% of limit
                self._send_alert(
                    AlertType.PERFORMANCE,
                    "WARNING",
                    f"Drawdown approaching limit: {self.metrics.max_drawdown:.2%}"
                )
            
            # Return alert
            if self.metrics.annualized_return < -0.2:  # -20% annual return
                self._send_alert(
                    AlertType.PERFORMANCE,
                    "WARNING",
                    f"Negative annual return: {self.metrics.annualized_return:.2%}"
                )
            
        except Exception as e:
            self.logger.error(f"Error checking performance alerts: {e}")
    
    def _check_risk_alerts(self):
        """Check risk-based alerts"""
        try:
            # VaR alert
            if self.metrics.var_95 > self.config.var_limit * 0.8:  # 80% of limit
                self._send_alert(
                    AlertType.SYSTEM,
                    "WARNING",
                    f"VaR approaching limit: {self.metrics.var_95:.2%}"
                )
            
            # Leverage alert
            current_leverage = self._calculate_current_leverage()
            if current_leverage > self.config.max_leverage * 0.8:  # 80% of limit
                self._send_alert(
                    AlertType.SYSTEM,
                    "WARNING",
                    f"Leverage approaching limit: {current_leverage:.2f}"
                )
            
        except Exception as e:
            self.logger.error(f"Error checking risk alerts: {e}")
    
    def _send_alert(self, alert_type: AlertType, severity: str, message: str):
        """Send alert to registered callbacks"""
        try:
            alert = Alert(
                alert_id=f"{self.config.name}_{int(time.time())}",
                alert_type=alert_type,
                severity=severity,
                message=message,
                timestamp=datetime.now(),
                metadata={'strategy': self.config.name}
            )
            
            for callback in self.alert_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    self.logger.error(f"Error in alert callback: {e}")
            
        except Exception as e:
            self.logger.error(f"Error sending alert: {e}")
    
    def add_alert_callback(self, callback: Callable[[Alert], None]):
        """Add alert callback function"""
        self.alert_callbacks.append(callback)
    
    def optimize_parameters(self, data: pd.DataFrame, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Optimize strategy parameters using specified method"""
        try:
            self.logger.info(f"Starting parameter optimization for {self.config.name}")
            
            if self.config.optimization_method == "bayesian":
                return self._bayesian_optimization(data, parameter_ranges)
            elif self.config.optimization_method == "grid":
                return self._grid_optimization(data, parameter_ranges)
            elif self.config.optimization_method == "random":
                return self._random_optimization(data, parameter_ranges)
            else:
                raise ValueError(f"Unknown optimization method: {self.config.optimization_method}")
                
        except Exception as e:
            self.logger.error(f"Parameter optimization failed: {e}")
            return {}
    
    def _bayesian_optimization(self, data: pd.DataFrame, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Bayesian optimization implementation"""
        # Placeholder for Bayesian optimization
        # This would use libraries like scikit-optimize or optuna
        self.logger.info("Bayesian optimization not implemented yet")
        return {}
    
    def _grid_optimization(self, data: pd.DataFrame, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Grid search optimization implementation"""
        # Placeholder for grid search optimization
        self.logger.info("Grid optimization not implemented yet")
        return {}
    
    def _random_optimization(self, data: pd.DataFrame, parameter_ranges: Dict[str, Tuple[float, float]]) -> Dict[str, Any]:
        """Random search optimization implementation"""
        # Placeholder for random search optimization
        self.logger.info("Random optimization not implemented yet")
        return {}
    
    def get_performance_report(self) -> Dict[str, Any]:
        """Generate comprehensive performance report"""
        try:
            report = {
                'strategy_info': {
                    'name': self.config.name,
                    'description': self.config.description,
                    'version': self.config.version,
                    'status': self.status.value,
                    'start_time': self.start_time.isoformat() if self.start_time else None,
                    'last_update': self.last_update.isoformat() if self.last_update else None
                },
                'performance_metrics': self.metrics.__dict__.copy(),
                'current_positions': self.current_positions.copy(),
                'portfolio_summary': {
                    'total_value': self.portfolio_value,
                    'cash_balance': self.cash_balance,
                    'unrealized_pnl': self.unrealized_pnl,
                    'realized_pnl': self.realized_pnl
                },
                'recent_trades': list(self.trade_history)[-10:],  # Last 10 trades
                'recent_signals': list(self.signal_history)[-10:],  # Last 10 signals
                'optimization_results': self.optimization_results.copy()
            }
            
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating performance report: {e}")
            return {}
    
    def save_state(self, filepath: str):
        """Save strategy state to file"""
        try:
            state = {
                'config': self.config.__dict__.copy(),
                'status': self.status.value,
                'current_positions': self.current_positions.copy(),
                'portfolio_value': self.portfolio_value,
                'cash_balance': self.cash_balance,
                'unrealized_pnl': self.unrealized_pnl,
                'realized_pnl': self.realized_pnl,
                'metrics': self.metrics.__dict__.copy(),
                'performance_history': list(self.performance_history),
                'signal_history': list(self.signal_history),
                'trade_history': list(self.trade_history),
                'optimization_results': self.optimization_results.copy(),
                'timestamp': datetime.now().isoformat()
            }
            
            with open(filepath, 'wb') as f:
                pickle.dump(state, f)
            
            self.logger.info(f"Strategy state saved to {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error saving strategy state: {e}")
    
    def load_state(self, filepath: str):
        """Load strategy state from file"""
        try:
            with open(filepath, 'rb') as f:
                state = pickle.load(f)
            
            # Restore state
            self.current_positions = state.get('current_positions', {})
            self.portfolio_value = state.get('portfolio_value', self.config.initial_capital)
            self.cash_balance = state.get('cash_balance', self.config.initial_capital)
            self.unrealized_pnl = state.get('unrealized_pnl', 0.0)
            self.realized_pnl = state.get('realized_pnl', 0.0)
            
            # Restore metrics
            metrics_data = state.get('metrics', {})
            for key, value in metrics_data.items():
                if hasattr(self.metrics, key):
                    setattr(self.metrics, key, value)
            
            # Restore history
            self.performance_history = deque(state.get('performance_history', []), maxlen=10000)
            self.signal_history = deque(state.get('signal_history', []), maxlen=10000)
            self.trade_history = deque(state.get('trade_history', []), maxlen=10000)
            
            # Restore optimization results
            self.optimization_results = state.get('optimization_results', {})
            
            self.logger.info(f"Strategy state loaded from {filepath}")
            
        except Exception as e:
            self.logger.error(f"Error loading strategy state: {e}")
    
    def pause(self):
        """Pause strategy execution"""
        with self.lock:
            if self.status == StrategyStatus.RUNNING:
                self.status = StrategyStatus.PAUSED
                self.logger.info(f"Strategy {self.config.name} paused")
    
    def resume(self):
        """Resume strategy execution"""
        with self.lock:
            if self.status == StrategyStatus.PAUSED:
                self.status = StrategyStatus.RUNNING
                self.logger.info(f"Strategy {self.config.name} resumed")
    
    def stop(self):
        """Stop strategy execution"""
        with self.lock:
            self.status = StrategyStatus.STOPPED
            self.stop_monitoring()
            self.logger.info(f"Strategy {self.config.name} stopped")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.stop()
        if exc_type:
            self.logger.error(f"Strategy exited with error: {exc_val}")

# Example enhanced strategy implementation
class EnhancedPairsTradingStrategy(EnhancedStrategyBase):
    """
    Enhanced pairs trading strategy with advanced features:
    - Cointegration-based pair selection
    - Dynamic position sizing
    - Risk management
    - Performance monitoring
    """
    
    def initialize(self):
        """Initialize pairs trading strategy"""
        self.pairs = []
        self.cointegration_results = {}
        self.zscore_threshold = self.config.parameters.get('zscore_threshold', 2.0)
        self.lookback_period = self.config.parameters.get('lookback_period', 252)
        self.rebalance_frequency = self.config.parameters.get('rebalance_frequency', 5)
        
        self.logger.info(f"Pairs trading strategy initialized with {len(self.config.symbols)} symbols")
    
    def generate_signals(self, data: pd.DataFrame) -> List[TradingSignal]:
        """Generate pairs trading signals"""
        signals = []
        
        try:
            # Find cointegrated pairs
            if len(self.config.symbols) >= 2:
                pairs = self._find_cointegrated_pairs(data)
                
                for pair in pairs:
                    # Calculate spread and z-score
                    spread = self._calculate_spread(data, pair)
                    zscore = self._calculate_zscore(spread)
                    
                    # Generate signals based on z-score
                    if abs(zscore) > self.zscore_threshold:
                        signal_type = SignalType.SELL if zscore > self.zscore_threshold else SignalType.BUY
                        
                        signal = TradingSignal(
                            signal_type=signal_type,
                            symbol=pair[0],  # Primary symbol
                            timestamp=datetime.now(),
                            confidence=min(abs(zscore) / self.zscore_threshold, 1.0),
                            strength=abs(zscore) / self.zscore_threshold,
                            metadata={
                                'pair': pair,
                                'zscore': zscore,
                                'spread': spread.iloc[-1] if not spread.empty else 0,
                                'strategy': 'pairs_trading'
                            },
                            strategy_name=self.config.name
                        )
                        
                        signals.append(signal)
            
            return signals
            
        except Exception as e:
            self.logger.error(f"Error generating pairs trading signals: {e}")
            return []
    
    def calculate_position_size(self, signal: TradingSignal, current_price: float) -> float:
        """Calculate position size for pairs trading"""
        try:
            # Base position size
            base_size = self.portfolio_value * self.config.max_position_size / current_price
            
            # Adjust for confidence and strength
            adjusted_size = base_size * signal.confidence * signal.strength
            
            # Apply Kelly criterion for position sizing
            if hasattr(signal.metadata, 'win_rate'):
                kelly_fraction = signal.metadata['win_rate'] * 2 - 1
                adjusted_size *= max(0, kelly_fraction)
            
            return adjusted_size
            
        except Exception as e:
            self.logger.error(f"Error calculating position size: {e}")
            return 0.0
    
    def _find_cointegrated_pairs(self, data: pd.DataFrame) -> List[Tuple[str, str]]:
        """Find cointegrated pairs using statistical tests"""
        # Placeholder implementation
        # This would use statsmodels.coint or similar
        return []
    
    def _calculate_spread(self, data: pd.DataFrame, pair: Tuple[str, str]) -> pd.Series:
        """Calculate spread between pair"""
        # Placeholder implementation
        return pd.Series()
    
    def _calculate_zscore(self, spread: pd.Series) -> float:
        """Calculate z-score of spread"""
        if len(spread) < 2:
            return 0.0
        
        mean = spread.mean()
        std = spread.std()
        
        if std == 0:
            return 0.0
        
        return (spread.iloc[-1] - mean) / std

# Export main classes
__all__ = [
    'EnhancedStrategyBase',
    'EnhancedPairsTradingStrategy',
    'StrategyStatus',
    'SignalType',
    'OrderType',
    'TradingSignal',
    'StrategyMetrics',
    'StrategyConfig'
]
