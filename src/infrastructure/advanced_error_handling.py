# Advanced Error Handling and Retry System
# Production-ready error handling with exponential backoff, circuit breakers, and comprehensive logging

import asyncio
import time
import random
import logging
from typing import Any, Callable, Dict, List, Optional, Type, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
from functools import wraps
import traceback
from datetime import datetime, timedelta
import threading
from collections import defaultdict, deque
import json

class ErrorSeverity(Enum):
    """Error severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class CircuitState(Enum):
    """Circuit breaker states"""
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Circuit is open, failing fast
    HALF_OPEN = "half_open"  # Testing if service is back

@dataclass
class RetryConfig:
    """Retry configuration"""
    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True
    retryable_exceptions: Tuple[Type[Exception], ...] = (Exception,)
    non_retryable_exceptions: Tuple[Type[Exception], ...] = ()

@dataclass
class CircuitBreakerConfig:
    """Circuit breaker configuration"""
    failure_threshold: int = 5
    recovery_timeout: float = 60.0
    expected_exception: Type[Exception] = Exception
    success_threshold: int = 3

@dataclass
class ErrorContext:
    """Error context information"""
    timestamp: datetime
    function_name: str
    error_type: str
    error_message: str
    severity: ErrorSeverity
    retry_count: int = 0
    circuit_state: Optional[CircuitState] = None
    additional_data: Dict[str, Any] = field(default_factory=dict)

class CircuitBreaker:
    """Circuit breaker implementation"""
    
    def __init__(self, config: CircuitBreakerConfig):
        self.config = config
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = None
        self.logger = logging.getLogger("CircuitBreaker")
    
    def can_execute(self) -> bool:
        """Check if execution is allowed"""
        if self.state == CircuitState.CLOSED:
            return True
        
        if self.state == CircuitState.OPEN:
            if time.time() - self.last_failure_time > self.config.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.success_count = 0
                return True
            return False
        
        if self.state == CircuitState.HALF_OPEN:
            return True
        
        return False
    
    def record_success(self):
        """Record successful execution"""
        if self.state == CircuitState.HALF_OPEN:
            self.success_count += 1
            if self.success_count >= self.config.success_threshold:
                self.state = CircuitState.CLOSED
                self.failure_count = 0
                self.logger.info("Circuit breaker closed - service recovered")
        
        elif self.state == CircuitState.CLOSED:
            self.failure_count = max(0, self.failure_count - 1)
    
    def record_failure(self):
        """Record failed execution"""
        self.failure_count += 1
        self.last_failure_time = time.time()
        
        if self.failure_count >= self.config.failure_threshold:
            self.state = CircuitState.OPEN
            self.logger.warning(f"Circuit breaker opened after {self.failure_count} failures")

class AdvancedErrorHandler:
    """Advanced error handling system"""
    
    def __init__(self):
        self.logger = logging.getLogger("AdvancedErrorHandler")
        self.error_history = deque(maxlen=10000)
        self.circuit_breakers: Dict[str, CircuitBreaker] = {}
        self.error_counts = defaultdict(int)
        self.alert_thresholds = {
            ErrorSeverity.LOW: 100,
            ErrorSeverity.MEDIUM: 50,
            ErrorSeverity.HIGH: 10,
            ErrorSeverity.CRITICAL: 1
        }
    
    def create_circuit_breaker(self, name: str, config: CircuitBreakerConfig) -> CircuitBreaker:
        """Create a circuit breaker"""
        circuit_breaker = CircuitBreaker(config)
        self.circuit_breakers[name] = circuit_breaker
        return circuit_breaker
    
    def get_circuit_breaker(self, name: str) -> Optional[CircuitBreaker]:
        """Get circuit breaker by name"""
        return self.circuit_breakers.get(name)
    
    def log_error(self, error_context: ErrorContext):
        """Log error with context"""
        self.error_history.append(error_context)
        self.error_counts[error_context.error_type] += 1
        
        # Log based on severity
        log_message = f"{error_context.function_name}: {error_context.error_message}"
        
        if error_context.severity == ErrorSeverity.CRITICAL:
            self.logger.critical(log_message)
        elif error_context.severity == ErrorSeverity.HIGH:
            self.logger.error(log_message)
        elif error_context.severity == ErrorSeverity.MEDIUM:
            self.logger.warning(log_message)
        else:
            self.logger.info(log_message)
        
        # Check alert thresholds
        self._check_alert_thresholds(error_context)
    
    def _check_alert_thresholds(self, error_context: ErrorContext):
        """Check if error thresholds are exceeded"""
        error_count = self.error_counts[error_context.error_type]
        threshold = self.alert_thresholds.get(error_context.severity, 0)
        
        if error_count >= threshold:
            self.logger.critical(
                f"ALERT: {error_context.error_type} errors exceeded threshold "
                f"({error_count}/{threshold})"
            )
    
    def get_error_stats(self) -> Dict[str, Any]:
        """Get error statistics"""
        return {
            'total_errors': len(self.error_history),
            'error_counts': dict(self.error_counts),
            'circuit_breakers': {
                name: {
                    'state': cb.state.value,
                    'failure_count': cb.failure_count,
                    'success_count': cb.success_count
                }
                for name, cb in self.circuit_breakers.items()
            }
        }

# Global error handler
error_handler = AdvancedErrorHandler()

def retry_with_exponential_backoff(
    config: RetryConfig = None,
    circuit_breaker_name: Optional[str] = None
):
    """Decorator for retry with exponential backoff"""
    if config is None:
        config = RetryConfig()
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            circuit_breaker = None
            if circuit_breaker_name:
                circuit_breaker = error_handler.get_circuit_breaker(circuit_breaker_name)
            
            last_exception = None
            
            for attempt in range(config.max_attempts):
                try:
                    # Check circuit breaker
                    if circuit_breaker and not circuit_breaker.can_execute():
                        raise Exception(f"Circuit breaker {circuit_breaker_name} is open")
                    
                    # Execute function
                    if asyncio.iscoroutinefunction(func):
                        result = await func(*args, **kwargs)
                    else:
                        result = func(*args, **kwargs)
                    
                    # Record success
                    if circuit_breaker:
                        circuit_breaker.record_success()
                    
                    return result
                
                except Exception as e:
                    last_exception = e
                    
                    # Check if exception is retryable
                    if isinstance(e, config.non_retryable_exceptions):
                        raise e
                    
                    if not isinstance(e, config.retryable_exceptions):
                        raise e
                    
                    # Record failure
                    if circuit_breaker:
                        circuit_breaker.record_failure()
                    
                    # Log error
                    error_context = ErrorContext(
                        timestamp=datetime.now(),
                        function_name=func.__name__,
                        error_type=type(e).__name__,
                        error_message=str(e),
                        severity=ErrorSeverity.MEDIUM,
                        retry_count=attempt,
                        circuit_state=circuit_breaker.state if circuit_breaker else None
                    )
                    error_handler.log_error(error_context)
                    
                    # Don't retry on last attempt
                    if attempt == config.max_attempts - 1:
                        break
                    
                    # Calculate delay
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    # Add jitter
                    if config.jitter:
                        delay *= (0.5 + random.random() * 0.5)
                    
                    # Wait before retry
                    await asyncio.sleep(delay)
            
            # All retries failed
            raise last_exception
        
        @wraps(func)
        def sync_wrapper(*args, **kwargs):
            circuit_breaker = None
            if circuit_breaker_name:
                circuit_breaker = error_handler.get_circuit_breaker(circuit_breaker_name)
            
            last_exception = None
            
            for attempt in range(config.max_attempts):
                try:
                    # Check circuit breaker
                    if circuit_breaker and not circuit_breaker.can_execute():
                        raise Exception(f"Circuit breaker {circuit_breaker_name} is open")
                    
                    # Execute function
                    result = func(*args, **kwargs)
                    
                    # Record success
                    if circuit_breaker:
                        circuit_breaker.record_success()
                    
                    return result
                
                except Exception as e:
                    last_exception = e
                    
                    # Check if exception is retryable
                    if isinstance(e, config.non_retryable_exceptions):
                        raise e
                    
                    if not isinstance(e, config.retryable_exceptions):
                        raise e
                    
                    # Record failure
                    if circuit_breaker:
                        circuit_breaker.record_failure()
                    
                    # Log error
                    error_context = ErrorContext(
                        timestamp=datetime.now(),
                        function_name=func.__name__,
                        error_type=type(e).__name__,
                        error_message=str(e),
                        severity=ErrorSeverity.MEDIUM,
                        retry_count=attempt,
                        circuit_state=circuit_breaker.state if circuit_breaker else None
                    )
                    error_handler.log_error(error_context)
                    
                    # Don't retry on last attempt
                    if attempt == config.max_attempts - 1:
                        break
                    
                    # Calculate delay
                    delay = min(
                        config.base_delay * (config.exponential_base ** attempt),
                        config.max_delay
                    )
                    
                    # Add jitter
                    if config.jitter:
                        delay *= (0.5 + random.random() * 0.5)
                    
                    # Wait before retry
                    time.sleep(delay)
            
            # All retries failed
            raise last_exception
        
        # Return appropriate wrapper based on function type
        if asyncio.iscoroutinefunction(func):
            return async_wrapper
        else:
            return sync_wrapper
    
    return decorator

def safe_execute(
    func: Callable,
    *args,
    default_return: Any = None,
    log_errors: bool = True,
    severity: ErrorSeverity = ErrorSeverity.MEDIUM,
    **kwargs
) -> Any:
    """Safely execute a function with error handling"""
    try:
        return func(*args, **kwargs)
    except Exception as e:
        if log_errors:
            error_context = ErrorContext(
                timestamp=datetime.now(),
                function_name=func.__name__,
                error_type=type(e).__name__,
                error_message=str(e),
                severity=severity,
                additional_data={'args': str(args), 'kwargs': str(kwargs)}
            )
            error_handler.log_error(error_context)
        
        return default_return

async def safe_execute_async(
    func: Callable,
    *args,
    default_return: Any = None,
    log_errors: bool = True,
    severity: ErrorSeverity = ErrorSeverity.MEDIUM,
    **kwargs
) -> Any:
    """Safely execute an async function with error handling"""
    try:
        if asyncio.iscoroutinefunction(func):
            return await func(*args, **kwargs)
        else:
            return func(*args, **kwargs)
    except Exception as e:
        if log_errors:
            error_context = ErrorContext(
                timestamp=datetime.now(),
                function_name=func.__name__,
                error_type=type(e).__name__,
                error_message=str(e),
                severity=severity,
                additional_data={'args': str(args), 'kwargs': str(kwargs)}
            )
            error_handler.log_error(error_context)
        
        return default_return

class TradingErrorHandler:
    """Specialized error handler for trading operations"""
    
    def __init__(self):
        self.logger = logging.getLogger("TradingErrorHandler")
        self.error_handler = error_handler
        
        # Create circuit breakers for different trading operations
        self.exchange_circuit_breaker = error_handler.create_circuit_breaker(
            "exchange",
            CircuitBreakerConfig(
                failure_threshold=5,
                recovery_timeout=30.0,
                expected_exception=Exception
            )
        )
        
        self.data_circuit_breaker = error_handler.create_circuit_breaker(
            "data_feed",
            CircuitBreakerConfig(
                failure_threshold=10,
                recovery_timeout=60.0,
                expected_exception=Exception
            )
        )
    
    def handle_exchange_error(self, error: Exception, operation: str) -> bool:
        """Handle exchange-related errors"""
        error_context = ErrorContext(
            timestamp=datetime.now(),
            function_name=f"exchange_{operation}",
            error_type=type(error).__name__,
            error_message=str(error),
            severity=ErrorSeverity.HIGH,
            additional_data={'operation': operation}
        )
        
        self.error_handler.log_error(error_context)
        
        # Record circuit breaker failure
        self.exchange_circuit_breaker.record_failure()
        
        return True
    
    def handle_data_error(self, error: Exception, data_source: str) -> bool:
        """Handle data-related errors"""
        error_context = ErrorContext(
            timestamp=datetime.now(),
            function_name=f"data_{data_source}",
            error_type=type(error).__name__,
            error_message=str(error),
            severity=ErrorSeverity.MEDIUM,
            additional_data={'data_source': data_source}
        )
        
        self.error_handler.log_error(error_context)
        
        # Record circuit breaker failure
        self.data_circuit_breaker.record_failure()
        
        return True

# Global trading error handler
trading_error_handler = TradingErrorHandler()

def get_error_handler() -> AdvancedErrorHandler:
    """Get global error handler"""
    return error_handler

def get_trading_error_handler() -> TradingErrorHandler:
    """Get trading error handler"""
    return trading_error_handler

