# Comprehensive Logging System for Quantitative Trading
# Production-ready logging with advanced monitoring, alerting, and analytics

import logging
import logging.handlers
import os
import sys
import time
import functools
import traceback
from datetime import datetime, timezone, timedelta
from typing import Any, Callable, Dict, Optional, Union, List, Tuple
import json
import threading
from pathlib import Path
import psutil
import gc
from contextlib import contextmanager
import asyncio
import queue
import sqlite3
import hashlib
from dataclasses import dataclass, field
from collections import defaultdict, deque
import numpy as np
import pandas as pd
from enum import Enum
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import requests
import websocket
from concurrent.futures import ThreadPoolExecutor
import pickle
import zlib
import base64

class ColoredFormatter(logging.Formatter):
    """Colored formatter for console output"""
    
    # ANSI color codes
    COLORS = {
        'DEBUG': '\033[36m',    # Cyan
        'INFO': '\033[32m',     # Green
        'WARNING': '\033[33m',  # Yellow
        'ERROR': '\033[31m',    # Red
        'CRITICAL': '\033[35m', # Magenta
        'RESET': '\033[0m'      # Reset
    }
    
    def format(self, record):
        # Add color to levelname
        if record.levelname in self.COLORS:
            record.levelname = f"{self.COLORS[record.levelname]}{record.levelname}{self.COLORS['RESET']}"
        
        return super().format(record)

class LogLevel(Enum):
    """Log level enumeration"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"

class AlertType(Enum):
    """Alert type enumeration"""
    PERFORMANCE = "PERFORMANCE"
    ERROR = "ERROR"
    TRADING = "TRADING"
    SYSTEM = "SYSTEM"
    SECURITY = "SECURITY"

@dataclass
class LogEntry:
    """Structured log entry"""
    timestamp: datetime
    level: LogLevel
    logger_name: str
    message: str
    function_name: Optional[str] = None
    line_number: Optional[int] = None
    thread_id: Optional[int] = None
    process_id: Optional[int] = None
    extra_data: Dict[str, Any] = field(default_factory=dict)
    performance_metrics: Optional[Dict[str, float]] = None
    trace_id: Optional[str] = None

@dataclass
class Alert:
    """Alert configuration and data"""
    alert_id: str
    alert_type: AlertType
    severity: str
    message: str
    timestamp: datetime
    metadata: Dict[str, Any] = field(default_factory=dict)
    resolved: bool = False
    resolved_at: Optional[datetime] = None

class AdvancedPerformanceLogger:
    """Advanced performance monitoring and logging with analytics"""
    
    def __init__(self, max_history: int = 10000):
        self.metrics = {}
        self.lock = threading.Lock()
        self.max_history = max_history
        self.alert_thresholds = {
            'execution_time': 5.0,  # seconds
            'memory_usage': 1000.0,  # MB
            'cpu_usage': 80.0,  # percentage
            'error_rate': 0.1  # 10%
        }
        self.alerts = []
        self.alert_callbacks = []
        
    def add_alert_callback(self, callback: Callable[[Alert], None]):
        """Add alert callback function"""
        self.alert_callbacks.append(callback)
    
    def log_performance(self, func_name: str, execution_time: float, memory_usage: float, 
                       cpu_usage: float, additional_metrics: Optional[Dict] = None,
                       error_occurred: bool = False):
        """Log performance metrics with advanced analytics"""
        with self.lock:
            if func_name not in self.metrics:
                self.metrics[func_name] = {
                    'execution_times': deque(maxlen=self.max_history),
                    'memory_usage': deque(maxlen=self.max_history),
                    'cpu_usage': deque(maxlen=self.max_history),
                    'call_count': 0,
                    'error_count': 0,
                    'total_time': 0.0,
                    'avg_time': 0.0,
                    'min_time': float('inf'),
                    'max_time': 0.0,
                    'percentiles': {},
                    'trends': {},
                    'additional_metrics': defaultdict(lambda: deque(maxlen=self.max_history))
                }
            
            metrics = self.metrics[func_name]
            metrics['execution_times'].append(execution_time)
            metrics['memory_usage'].append(memory_usage)
            metrics['cpu_usage'].append(cpu_usage)
            metrics['call_count'] += 1
            
            if error_occurred:
                metrics['error_count'] += 1
            
            metrics['total_time'] += execution_time
            metrics['avg_time'] = metrics['total_time'] / metrics['call_count']
            metrics['min_time'] = min(metrics['min_time'], execution_time)
            metrics['max_time'] = max(metrics['max_time'], execution_time)
            
            # Calculate percentiles
            if len(metrics['execution_times']) >= 10:
                times_array = np.array(metrics['execution_times'])
                metrics['percentiles'] = {
                    'p50': np.percentile(times_array, 50),
                    'p90': np.percentile(times_array, 90),
                    'p95': np.percentile(times_array, 95),
                    'p99': np.percentile(times_array, 99)
                }
            
            # Calculate trends
            if len(metrics['execution_times']) >= 20:
                recent_times = list(metrics['execution_times'])[-10:]
                older_times = list(metrics['execution_times'])[-20:-10]
                metrics['trends'] = {
                    'recent_avg': np.mean(recent_times),
                    'older_avg': np.mean(older_times),
                    'trend_direction': 'improving' if np.mean(recent_times) < np.mean(older_times) else 'degrading'
                }
            
            if additional_metrics:
                for key, value in additional_metrics.items():
                    metrics['additional_metrics'][key].append(value)
            
            # Check for alerts
            self._check_performance_alerts(func_name, metrics)
    
    def _check_performance_alerts(self, func_name: str, metrics: Dict[str, Any]):
        """Check for performance alerts"""
        alerts_to_send = []
        
        # Execution time alert
        if metrics['avg_time'] > self.alert_thresholds['execution_time']:
            alert = Alert(
                alert_id=f"perf_time_{func_name}_{int(time.time())}",
                alert_type=AlertType.PERFORMANCE,
                severity="WARNING",
                message=f"Function {func_name} average execution time ({metrics['avg_time']:.2f}s) exceeds threshold",
                timestamp=datetime.now(timezone.utc),
                metadata={'function': func_name, 'avg_time': metrics['avg_time'], 'threshold': self.alert_thresholds['execution_time']}
            )
            alerts_to_send.append(alert)
        
        # Memory usage alert
        if len(metrics['memory_usage']) > 0 and np.mean(metrics['memory_usage']) > self.alert_thresholds['memory_usage']:
            alert = Alert(
                alert_id=f"perf_memory_{func_name}_{int(time.time())}",
                alert_type=AlertType.PERFORMANCE,
                severity="WARNING",
                message=f"Function {func_name} average memory usage ({np.mean(metrics['memory_usage']):.2f}MB) exceeds threshold",
                timestamp=datetime.now(timezone.utc),
                metadata={'function': func_name, 'avg_memory': np.mean(metrics['memory_usage']), 'threshold': self.alert_thresholds['memory_usage']}
            )
            alerts_to_send.append(alert)
        
        # Error rate alert
        error_rate = metrics['error_count'] / metrics['call_count'] if metrics['call_count'] > 0 else 0
        if error_rate > self.alert_thresholds['error_rate']:
            alert = Alert(
                alert_id=f"perf_error_{func_name}_{int(time.time())}",
                alert_type=AlertType.ERROR,
                severity="CRITICAL",
                message=f"Function {func_name} error rate ({error_rate:.2%}) exceeds threshold",
                timestamp=datetime.now(timezone.utc),
                metadata={'function': func_name, 'error_rate': error_rate, 'threshold': self.alert_thresholds['error_rate']}
            )
            alerts_to_send.append(alert)
        
        # Send alerts
        for alert in alerts_to_send:
            self.alerts.append(alert)
            for callback in self.alert_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    print(f"Error in alert callback: {e}")
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        with self.lock:
            summary = {}
            for func_name, metrics in self.metrics.items():
                error_rate = metrics['error_count'] / metrics['call_count'] if metrics['call_count'] > 0 else 0
                
                summary[func_name] = {
                    'call_count': metrics['call_count'],
                    'error_count': metrics['error_count'],
                    'error_rate': error_rate,
                    'avg_time': metrics['avg_time'],
                    'min_time': metrics['min_time'],
                    'max_time': metrics['max_time'],
                    'total_time': metrics['total_time'],
                    'percentiles': metrics['percentiles'],
                    'trends': metrics['trends'],
                    'avg_memory': np.mean(metrics['memory_usage']) if metrics['memory_usage'] else 0,
                    'avg_cpu': np.mean(metrics['cpu_usage']) if metrics['cpu_usage'] else 0
                }
            return summary
    
    def get_performance_analytics(self) -> Dict[str, Any]:
        """Get advanced performance analytics"""
        with self.lock:
            analytics = {
                'overall_stats': {
                    'total_functions': len(self.metrics),
                    'total_calls': sum(m['call_count'] for m in self.metrics.values()),
                    'total_errors': sum(m['error_count'] for m in self.metrics.values()),
                    'total_execution_time': sum(m['total_time'] for m in self.metrics.values())
                },
                'top_slowest_functions': [],
                'top_memory_consumers': [],
                'top_error_prone_functions': [],
                'performance_trends': {}
            }
            
            # Top slowest functions
            func_times = [(name, m['avg_time']) for name, m in self.metrics.items()]
            analytics['top_slowest_functions'] = sorted(func_times, key=lambda x: x[1], reverse=True)[:10]
            
            # Top memory consumers
            func_memory = [(name, np.mean(m['memory_usage']) if m['memory_usage'] else 0) for name, m in self.metrics.items()]
            analytics['top_memory_consumers'] = sorted(func_memory, key=lambda x: x[1], reverse=True)[:10]
            
            # Top error-prone functions
            func_errors = [(name, m['error_count'] / m['call_count'] if m['call_count'] > 0 else 0) for name, m in self.metrics.items()]
            analytics['top_error_prone_functions'] = sorted(func_errors, key=lambda x: x[1], reverse=True)[:10]
            
            return analytics
    
    def reset_metrics(self):
        """Reset all performance metrics"""
        with self.lock:
            self.metrics.clear()
            self.alerts.clear()

class AdvancedTradingLogger:
    """Advanced logging system for trading applications with analytics and alerting"""
    
    def __init__(self, name: str = "TradingSystem", log_level: str = "INFO", 
                 enable_database: bool = True, enable_analytics: bool = True):
        self.name = name
        self.log_level = getattr(logging, log_level.upper())
        self.performance_logger = AdvancedPerformanceLogger()
        self.enable_database = enable_database
        self.enable_analytics = enable_analytics
        
        # Create logger
        self.logger = logging.getLogger(name)
        self.logger.setLevel(self.log_level)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            self._setup_handlers()
        
        # Setup database if enabled
        if self.enable_database:
            self._setup_database()
        
        # Setup analytics if enabled
        if self.enable_analytics:
            self._setup_analytics()
        
        # Alert system
        self.alert_callbacks = []
        self.alert_queue = queue.Queue()
        self.alert_thread = threading.Thread(target=self._process_alerts, daemon=True)
        self.alert_thread.start()
        
        # Log aggregation
        self.log_buffer = deque(maxlen=1000)
        self.buffer_lock = threading.Lock()
        
        # Trace ID generation
        self.trace_counter = 0
        self.trace_lock = threading.Lock()
    
    def _setup_database(self):
        """Setup SQLite database for log storage"""
        self.db_path = Path("logs") / f"{self.name.lower()}_logs.db"
        self.db_path.parent.mkdir(exist_ok=True)
        
        # Create database connection
        self.db_conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.db_cursor = self.db_conn.cursor()
        
        # Create tables
        self.db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS log_entries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                level TEXT NOT NULL,
                logger_name TEXT NOT NULL,
                message TEXT NOT NULL,
                function_name TEXT,
                line_number INTEGER,
                thread_id INTEGER,
                process_id INTEGER,
                extra_data TEXT,
                performance_metrics TEXT,
                trace_id TEXT
            )
        ''')
        
        self.db_cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alert_id TEXT UNIQUE NOT NULL,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                metadata TEXT,
                resolved BOOLEAN DEFAULT FALSE,
                resolved_at TEXT
            )
        ''')
        
        self.db_conn.commit()
    
    def _setup_analytics(self):
        """Setup analytics system"""
        self.analytics_data = {
            'log_counts': defaultdict(int),
            'error_patterns': defaultdict(int),
            'performance_trends': defaultdict(list),
            'trading_activity': defaultdict(list),
            'system_metrics': defaultdict(list)
        }
        self.analytics_lock = threading.Lock()
    
    def _process_alerts(self):
        """Process alerts in background thread"""
        while True:
            try:
                alert = self.alert_queue.get(timeout=1)
                self._send_alert(alert)
                self.alert_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing alert: {e}")
    
    def _send_alert(self, alert: Alert):
        """Send alert through configured channels"""
        # Store in database
        if self.enable_database:
            try:
                self.db_cursor.execute('''
                    INSERT OR REPLACE INTO alerts 
                    (alert_id, alert_type, severity, message, timestamp, metadata, resolved, resolved_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    alert.alert_id,
                    alert.alert_type.value,
                    alert.severity,
                    alert.message,
                    alert.timestamp.isoformat(),
                    json.dumps(alert.metadata),
                    alert.resolved,
                    alert.resolved_at.isoformat() if alert.resolved_at else None
                ))
                self.db_conn.commit()
            except Exception as e:
                print(f"Error storing alert in database: {e}")
        
        # Call alert callbacks
        for callback in self.alert_callbacks:
            try:
                callback(alert)
            except Exception as e:
                print(f"Error in alert callback: {e}")
    
    def add_alert_callback(self, callback: Callable[[Alert], None]):
        """Add alert callback function"""
        self.alert_callbacks.append(callback)
    
    def _generate_trace_id(self) -> str:
        """Generate unique trace ID"""
        with self.trace_lock:
            self.trace_counter += 1
            timestamp = int(time.time() * 1000000)  # microseconds
            return f"{self.name}_{timestamp}_{self.trace_counter}"
    
    def _log_to_database(self, log_entry: LogEntry):
        """Log entry to database"""
        if not self.enable_database:
            return
        
        try:
            self.db_cursor.execute('''
                INSERT INTO log_entries 
                (timestamp, level, logger_name, message, function_name, line_number, 
                 thread_id, process_id, extra_data, performance_metrics, trace_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                log_entry.timestamp.isoformat(),
                log_entry.level.value,
                log_entry.logger_name,
                log_entry.message,
                log_entry.function_name,
                log_entry.line_number,
                log_entry.thread_id,
                log_entry.process_id,
                json.dumps(log_entry.extra_data),
                json.dumps(log_entry.performance_metrics) if log_entry.performance_metrics else None,
                log_entry.trace_id
            ))
            self.db_conn.commit()
        except Exception as e:
            print(f"Error logging to database: {e}")
    
    def _update_analytics(self, log_entry: LogEntry):
        """Update analytics data"""
        if not self.enable_analytics:
            return
        
        with self.analytics_lock:
            # Log counts
            self.analytics_data['log_counts'][log_entry.level.value] += 1
            
            # Error patterns
            if log_entry.level in [LogLevel.ERROR, LogLevel.CRITICAL]:
                error_hash = hashlib.md5(log_entry.message.encode()).hexdigest()[:8]
                self.analytics_data['error_patterns'][error_hash] += 1
            
            # Performance trends
            if log_entry.performance_metrics:
                for metric, value in log_entry.performance_metrics.items():
                    self.analytics_data['performance_trends'][metric].append({
                        'timestamp': log_entry.timestamp,
                        'value': value
                    })
            
            # Trading activity
            if 'trade_data' in log_entry.extra_data:
                self.analytics_data['trading_activity']['trades'].append({
                    'timestamp': log_entry.timestamp,
                    'data': log_entry.extra_data['trade_data']
                })
    
    def _setup_handlers(self):
        """Setup enhanced logging handlers"""
        # Console handler with colors
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(self.log_level)
        
        console_formatter = ColoredFormatter(
            '%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)
        
        # File handler for all logs
        log_dir = Path("logs")
        log_dir.mkdir(exist_ok=True)
        
        file_handler = logging.handlers.RotatingFileHandler(
            log_dir / f"{self.name.lower()}.log",
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        file_handler.setLevel(logging.DEBUG)
        
        file_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)-20s | %(funcName)-15s | %(lineno)-4d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(file_formatter)
        self.logger.addHandler(file_handler)
        
        # Error file handler
        error_handler = logging.handlers.RotatingFileHandler(
            log_dir / f"{self.name.lower()}_errors.log",
            maxBytes=5*1024*1024,  # 5MB
            backupCount=3
        )
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(file_formatter)
        self.logger.addHandler(error_handler)
        
        # Trading-specific handler
        trading_handler = logging.handlers.RotatingFileHandler(
            log_dir / f"{self.name.lower()}_trading.log",
            maxBytes=20*1024*1024,  # 20MB
            backupCount=10
        )
        trading_handler.setLevel(logging.INFO)
        trading_handler.setFormatter(file_formatter)
        self.logger.addHandler(trading_handler)
        
        # Performance handler
        performance_handler = logging.handlers.RotatingFileHandler(
            log_dir / f"{self.name.lower()}_performance.log",
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5
        )
        performance_handler.setLevel(logging.INFO)
        performance_handler.setFormatter(file_formatter)
        self.logger.addHandler(performance_handler)
    
    def _create_log_entry(self, level: LogLevel, message: str, **kwargs) -> LogEntry:
        """Create structured log entry"""
        frame = traceback.extract_stack()[-2]
        
        return LogEntry(
            timestamp=datetime.now(timezone.utc),
            level=level,
            logger_name=self.name,
            message=message,
            function_name=frame.name,
            line_number=frame.lineno,
            thread_id=threading.get_ident(),
            process_id=os.getpid(),
            extra_data=kwargs.get('extra_data', {}),
            performance_metrics=kwargs.get('performance_metrics'),
            trace_id=kwargs.get('trace_id', self._generate_trace_id())
        )
    
    def debug(self, message: str, **kwargs):
        """Log debug message with enhanced features"""
        log_entry = self._create_log_entry(LogLevel.DEBUG, message, **kwargs)
        self.logger.debug(message, extra=kwargs)
        
        # Store in buffer
        with self.buffer_lock:
            self.log_buffer.append(log_entry)
        
        # Update analytics
        self._update_analytics(log_entry)
        
        # Log to database
        self._log_to_database(log_entry)
    
    def info(self, message: str, **kwargs):
        """Log info message with enhanced features"""
        log_entry = self._create_log_entry(LogLevel.INFO, message, **kwargs)
        self.logger.info(message, extra=kwargs)
        
        # Store in buffer
        with self.buffer_lock:
            self.log_buffer.append(log_entry)
        
        # Update analytics
        self._update_analytics(log_entry)
        
        # Log to database
        self._log_to_database(log_entry)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with enhanced features"""
        log_entry = self._create_log_entry(LogLevel.WARNING, message, **kwargs)
        self.logger.warning(message, extra=kwargs)
        
        # Store in buffer
        with self.buffer_lock:
            self.log_buffer.append(log_entry)
        
        # Update analytics
        self._update_analytics(log_entry)
        
        # Log to database
        self._log_to_database(log_entry)
    
    def error(self, message: str, **kwargs):
        """Log error message with enhanced features"""
        log_entry = self._create_log_entry(LogLevel.ERROR, message, **kwargs)
        self.logger.error(message, extra=kwargs)
        
        # Store in buffer
        with self.buffer_lock:
            self.log_buffer.append(log_entry)
        
        # Update analytics
        self._update_analytics(log_entry)
        
        # Log to database
        self._log_to_database(log_entry)
        
        # Create error alert
        alert = Alert(
            alert_id=f"error_{int(time.time())}_{hashlib.md5(message.encode()).hexdigest()[:8]}",
            alert_type=AlertType.ERROR,
            severity="ERROR",
            message=message,
            timestamp=datetime.now(timezone.utc),
            metadata=kwargs.get('extra_data', {})
        )
        self.alert_queue.put(alert)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with enhanced features"""
        log_entry = self._create_log_entry(LogLevel.CRITICAL, message, **kwargs)
        self.logger.critical(message, extra=kwargs)
        
        # Store in buffer
        with self.buffer_lock:
            self.log_buffer.append(log_entry)
        
        # Update analytics
        self._update_analytics(log_entry)
        
        # Log to database
        self._log_to_database(log_entry)
        
        # Create critical alert
        alert = Alert(
            alert_id=f"critical_{int(time.time())}_{hashlib.md5(message.encode()).hexdigest()[:8]}",
            alert_type=AlertType.SYSTEM,
            severity="CRITICAL",
            message=message,
            timestamp=datetime.now(timezone.utc),
            metadata=kwargs.get('extra_data', {})
        )
        self.alert_queue.put(alert)
    
    def log_trade(self, trade_data: Dict[str, Any]):
        """Log trading activity with enhanced features"""
        trade_message = f"TRADE | {trade_data.get('action', 'UNKNOWN')} | " \
                       f"Symbol: {trade_data.get('symbol', 'N/A')} | " \
                       f"Quantity: {trade_data.get('quantity', 'N/A')} | " \
                       f"Price: {trade_data.get('price', 'N/A')} | " \
                       f"Order ID: {trade_data.get('order_id', 'N/A')}"
        
        self.info(trade_message, extra_data={'trade_data': trade_data})
    
    def log_order(self, order_data: Dict[str, Any]):
        """Log order activity with enhanced features"""
        order_message = f"ORDER | {order_data.get('status', 'UNKNOWN')} | " \
                       f"Symbol: {order_data.get('symbol', 'N/A')} | " \
                       f"Side: {order_data.get('side', 'N/A')} | " \
                       f"Type: {order_data.get('type', 'N/A')} | " \
                       f"Order ID: {order_data.get('order_id', 'N/A')}"
        
        self.info(order_message, extra_data={'order_data': order_data})
    
    def log_strategy_signal(self, signal_data: Dict[str, Any]):
        """Log strategy signal with enhanced features"""
        signal_message = f"SIGNAL | {signal_data.get('strategy', 'UNKNOWN')} | " \
                        f"Symbol: {signal_data.get('symbol', 'N/A')} | " \
                        f"Action: {signal_data.get('action', 'N/A')} | " \
                        f"Strength: {signal_data.get('strength', 'N/A')} | " \
                        f"Confidence: {signal_data.get('confidence', 'N/A')}"
        
        self.info(signal_message, extra_data={'signal_data': signal_data})
    
    def log_performance_metrics(self):
        """Log performance metrics summary with analytics"""
        summary = self.performance_logger.get_performance_summary()
        
        for func_name, metrics in summary.items():
            perf_message = f"PERF | {func_name} | " \
                          f"Calls: {metrics['call_count']} | " \
                          f"Errors: {metrics['error_count']} | " \
                          f"Error Rate: {metrics['error_rate']:.2%} | " \
                          f"Avg: {metrics['avg_time']:.4f}s | " \
                          f"Min: {metrics['min_time']:.4f}s | " \
                          f"Max: {metrics['max_time']:.4f}s | " \
                          f"Total: {metrics['total_time']:.4f}s"
            
            self.info(perf_message, extra_data={'performance_metrics': metrics})
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get comprehensive performance summary"""
        return self.performance_logger.get_performance_summary()
    
    def get_performance_analytics(self) -> Dict[str, Any]:
        """Get advanced performance analytics"""
        return self.performance_logger.get_performance_analytics()
    
    def get_analytics_summary(self) -> Dict[str, Any]:
        """Get analytics summary"""
        with self.analytics_lock:
            return {
                'log_counts': dict(self.analytics_data['log_counts']),
                'error_patterns': dict(self.analytics_data['error_patterns']),
                'performance_trends': {
                    metric: len(trends) for metric, trends in self.analytics_data['performance_trends'].items()
                },
                'trading_activity': {
                    'total_trades': len(self.analytics_data['trading_activity']['trades'])
                }
            }
    
    def get_recent_logs(self, limit: int = 100) -> List[LogEntry]:
        """Get recent log entries"""
        with self.buffer_lock:
            return list(self.log_buffer)[-limit:]
    
    def query_logs(self, start_time: Optional[datetime] = None, 
                   end_time: Optional[datetime] = None,
                   level: Optional[LogLevel] = None,
                   function_name: Optional[str] = None) -> List[LogEntry]:
        """Query logs from database"""
        if not self.enable_database:
            return []
        
        query = "SELECT * FROM log_entries WHERE 1=1"
        params = []
        
        if start_time:
            query += " AND timestamp >= ?"
            params.append(start_time.isoformat())
        
        if end_time:
            query += " AND timestamp <= ?"
            params.append(end_time.isoformat())
        
        if level:
            query += " AND level = ?"
            params.append(level.value)
        
        if function_name:
            query += " AND function_name = ?"
            params.append(function_name)
        
        query += " ORDER BY timestamp DESC LIMIT 1000"
        
        try:
            self.db_cursor.execute(query, params)
            rows = self.db_cursor.fetchall()
            
            log_entries = []
            for row in rows:
                log_entry = LogEntry(
                    timestamp=datetime.fromisoformat(row[1]),
                    level=LogLevel(row[2]),
                    logger_name=row[3],
                    message=row[4],
                    function_name=row[5],
                    line_number=row[6],
                    thread_id=row[7],
                    process_id=row[8],
                    extra_data=json.loads(row[9]) if row[9] else {},
                    performance_metrics=json.loads(row[10]) if row[10] else None,
                    trace_id=row[11]
                )
                log_entries.append(log_entry)
            
            return log_entries
        except Exception as e:
            self.error(f"Error querying logs: {e}")
            return []
    
    def get_alerts(self, resolved: Optional[bool] = None) -> List[Alert]:
        """Get alerts from database"""
        if not self.enable_database:
            return []
        
        query = "SELECT * FROM alerts WHERE 1=1"
        params = []
        
        if resolved is not None:
            query += " AND resolved = ?"
            params.append(resolved)
        
        query += " ORDER BY timestamp DESC LIMIT 1000"
        
        try:
            self.db_cursor.execute(query, params)
            rows = self.db_cursor.fetchall()
            
            alerts = []
            for row in rows:
                alert = Alert(
                    alert_id=row[1],
                    alert_type=AlertType(row[2]),
                    severity=row[3],
                    message=row[4],
                    timestamp=datetime.fromisoformat(row[5]),
                    metadata=json.loads(row[6]) if row[6] else {},
                    resolved=bool(row[7]),
                    resolved_at=datetime.fromisoformat(row[8]) if row[8] else None
                )
                alerts.append(alert)
            
            return alerts
        except Exception as e:
            self.error(f"Error querying alerts: {e}")
            return []
    
    def resolve_alert(self, alert_id: str):
        """Resolve an alert"""
        if not self.enable_database:
            return
        
        try:
            self.db_cursor.execute(
                "UPDATE alerts SET resolved = TRUE, resolved_at = ? WHERE alert_id = ?",
                (datetime.now(timezone.utc).isoformat(), alert_id)
            )
            self.db_conn.commit()
        except Exception as e:
            self.error(f"Error resolving alert: {e}")
    
    def reset_performance_metrics(self):
        """Reset performance metrics"""
        self.performance_logger.reset_metrics()
    
    def reset_analytics(self):
        """Reset analytics data"""
        with self.analytics_lock:
            self.analytics_data = {
                'log_counts': defaultdict(int),
                'error_patterns': defaultdict(int),
                'performance_trends': defaultdict(list),
                'trading_activity': defaultdict(list),
                'system_metrics': defaultdict(list)
            }
    
    def close(self):
        """Close logger and cleanup resources"""
        if self.enable_database and hasattr(self, 'db_conn'):
            self.db_conn.close()
        
        # Wait for alert processing to complete
        self.alert_queue.join()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

# Backward compatibility
TradingLogger = AdvancedTradingLogger
PerformanceLogger = AdvancedPerformanceLogger

# Global logger instances
_loggers: Dict[str, AdvancedTradingLogger] = {}

def get_logger(name: str = "TradingSystem", log_level: str = "INFO", 
               enable_database: bool = True, enable_analytics: bool = True) -> AdvancedTradingLogger:
    """Get or create advanced logger instance"""
    if name not in _loggers:
        _loggers[name] = AdvancedTradingLogger(name, log_level, enable_database, enable_analytics)
    return _loggers[name]

def log_function_calls(logger: Optional[AdvancedTradingLogger] = None):
    """Enhanced decorator to log function calls with performance metrics and analytics"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if logger is None:
                logger_instance = get_logger(func.__module__)
            else:
                logger_instance = logger
            
            # Start performance monitoring
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            start_cpu = psutil.Process().cpu_percent()
            
            # Generate trace ID
            trace_id = logger_instance._generate_trace_id()
            
            try:
                logger_instance.debug(f"Calling {func.__name__} with args={len(args)}, kwargs={list(kwargs.keys())}", 
                                    trace_id=trace_id)
                
                # Execute function
                result = func(*args, **kwargs)
                
                # Log successful execution
                logger_instance.debug(f"Successfully executed {func.__name__}", trace_id=trace_id)
                
                return result
                
            except Exception as e:
                # Log error with enhanced details
                error_details = {
                    'function': func.__name__,
                    'args_count': len(args),
                    'kwargs_keys': list(kwargs.keys()),
                    'error_type': type(e).__name__,
                    'error_message': str(e),
                    'traceback': traceback.format_exc()
                }
                
                logger_instance.error(f"Error in {func.__name__}: {str(e)}", 
                                    extra_data=error_details, trace_id=trace_id)
                raise
                
            finally:
                # Calculate performance metrics
                end_time = time.time()
                end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
                end_cpu = psutil.Process().cpu_percent()
                
                execution_time = end_time - start_time
                memory_usage = end_memory - start_memory
                cpu_usage = end_cpu - start_cpu
                
                # Log performance with enhanced metrics
                performance_metrics = {
                    'execution_time': execution_time,
                    'memory_usage': memory_usage,
                    'cpu_usage': cpu_usage,
                    'start_memory': start_memory,
                    'end_memory': end_memory,
                    'start_cpu': start_cpu,
                    'end_cpu': end_cpu
                }
                
                # Log performance
                logger_instance.performance_logger.log_performance(
                    func.__name__,
                    execution_time,
                    memory_usage,
                    cpu_usage,
                    additional_metrics=performance_metrics,
                    error_occurred=bool(sys.exc_info()[0])
                )
                
                logger_instance.debug(f"Performance: {execution_time:.4f}s, {memory_usage:.2f}MB, {cpu_usage:.2f}%", 
                                    performance_metrics=performance_metrics, trace_id=trace_id)
        
        return wrapper
    return decorator

def log_performance(logger: Optional[AdvancedTradingLogger] = None):
    """Enhanced decorator to log performance metrics only with analytics"""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if logger is None:
                logger_instance = get_logger(func.__module__)
            else:
                logger_instance = logger
            
            # Start performance monitoring
            start_time = time.time()
            start_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
            start_cpu = psutil.Process().cpu_percent()
            
            try:
                result = func(*args, **kwargs)
                return result
                
            finally:
                # Calculate performance metrics
                end_time = time.time()
                end_memory = psutil.Process().memory_info().rss / 1024 / 1024  # MB
                end_cpu = psutil.Process().cpu_percent()
                
                execution_time = end_time - start_time
                memory_usage = end_memory - start_memory
                cpu_usage = end_cpu - start_cpu
                
                # Enhanced performance metrics
                performance_metrics = {
                    'execution_time': execution_time,
                    'memory_usage': memory_usage,
                    'cpu_usage': cpu_usage,
                    'start_memory': start_memory,
                    'end_memory': end_memory,
                    'start_cpu': start_cpu,
                    'end_cpu': end_cpu,
                    'gc_count': gc.get_count(),
                    'thread_count': threading.active_count()
                }
                
                # Log performance
                logger_instance.performance_logger.log_performance(
                    func.__name__,
                    execution_time,
                    memory_usage,
                    cpu_usage,
                    additional_metrics=performance_metrics,
                    error_occurred=bool(sys.exc_info()[0])
                )
        
        return wrapper
    return decorator

@contextmanager
def log_context(logger: AdvancedTradingLogger, context_name: str, **context_data):
    """Enhanced context manager for logging operations with analytics"""
    trace_id = logger._generate_trace_id()
    logger.info(f"Starting {context_name}", extra_data=context_data, trace_id=trace_id)
    start_time = time.time()
    
    try:
        yield logger
    except Exception as e:
        logger.error(f"Error in {context_name}: {str(e)}", 
                    extra_data={**context_data, 'error': str(e), 'traceback': traceback.format_exc()}, 
                    trace_id=trace_id)
        raise
    finally:
        execution_time = time.time() - start_time
        logger.info(f"Completed {context_name} in {execution_time:.4f}s", 
                   extra_data={**context_data, 'execution_time': execution_time}, 
                   trace_id=trace_id)

def setup_logging(log_level: str = "INFO", log_dir: str = "logs", 
                  enable_database: bool = True, enable_analytics: bool = True):
    """Setup global logging configuration with enhanced features"""
    # Create log directory
    Path(log_dir).mkdir(exist_ok=True)
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    
    console_formatter = ColoredFormatter(
        '%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(console_formatter)
    root_logger.addHandler(console_handler)
    
    # File handler
    file_handler = logging.handlers.RotatingFileHandler(
        Path(log_dir) / "trading_system.log",
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    
    file_formatter = logging.Formatter(
        '%(asctime)s | %(levelname)-8s | %(name)-20s | %(funcName)-15s | %(lineno)-4d | %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(file_formatter)
    root_logger.addHandler(file_handler)
    
    # Initialize default logger with enhanced features
    global default_logger
    default_logger = get_logger("TradingSystem", log_level, enable_database, enable_analytics)

# Initialize default logger
default_logger = get_logger("TradingSystem")

# Export main functions and classes
__all__ = [
    'get_logger',
    'log_function_calls',
    'log_performance',
    'log_context',
    'setup_logging',
    'AdvancedTradingLogger',
    'AdvancedPerformanceLogger',
    'ColoredFormatter',
    'LogLevel',
    'AlertType',
    'LogEntry',
    'Alert',
    'TradingLogger',  # Backward compatibility
    'PerformanceLogger'  # Backward compatibility
]
