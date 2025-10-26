# Advanced Monitoring and Alerting System
# Production-ready monitoring with metrics collection, alerting, and dashboard integration

import asyncio
import time
import json
import logging
from typing import Any, Dict, List, Optional, Callable, Union
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime, timedelta
import threading
from collections import defaultdict, deque
import statistics
import psutil
import requests
from pathlib import Path
import smtplib
from email.mime.text import MimeText
from email.mime.multipart import MimeMultipart
import websockets
import aiohttp

class MetricType(Enum):
    """Metric type enumeration"""
    COUNTER = "counter"
    GAUGE = "gauge"
    HISTOGRAM = "histogram"
    SUMMARY = "summary"

class AlertSeverity(Enum):
    """Alert severity levels"""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class AlertChannel(Enum):
    """Alert notification channels"""
    EMAIL = "email"
    SLACK = "slack"
    WEBHOOK = "webhook"
    LOG = "log"
    DASHBOARD = "dashboard"

@dataclass
class Metric:
    """Metric data structure"""
    name: str
    value: float
    timestamp: datetime
    labels: Dict[str, str] = field(default_factory=dict)
    metric_type: MetricType = MetricType.GAUGE

@dataclass
class AlertRule:
    """Alert rule configuration"""
    name: str
    metric_name: str
    condition: str  # e.g., "value > 100"
    severity: AlertSeverity
    channels: List[AlertChannel]
    cooldown_seconds: int = 300
    enabled: bool = True

@dataclass
class Alert:
    """Alert data structure"""
    rule_name: str
    metric_name: str
    value: float
    threshold: float
    severity: AlertSeverity
    timestamp: datetime
    message: str
    resolved: bool = False

class MetricsCollector:
    """Metrics collection system"""
    
    def __init__(self):
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=10000))
        self.counters: Dict[str, float] = defaultdict(float)
        self.histograms: Dict[str, List[float]] = defaultdict(list)
        self.lock = threading.RLock()
        self.logger = logging.getLogger("MetricsCollector")
    
    def record_metric(self, metric: Metric):
        """Record a metric"""
        with self.lock:
            self.metrics[metric.name].append(metric)
            
            if metric.metric_type == MetricType.COUNTER:
                self.counters[metric.name] += metric.value
            elif metric.metric_type == MetricType.HISTOGRAM:
                self.histograms[metric.name].append(metric.value)
    
    def get_metric_value(self, name: str, labels: Optional[Dict[str, str]] = None) -> Optional[float]:
        """Get current metric value"""
        with self.lock:
            if name not in self.metrics:
                return None
            
            metrics = self.metrics[name]
            if not metrics:
                return None
            
            # Filter by labels if provided
            if labels:
                filtered_metrics = [
                    m for m in metrics
                    if all(m.labels.get(k) == v for k, v in labels.items())
                ]
                if not filtered_metrics:
                    return None
                return filtered_metrics[-1].value
            
            return metrics[-1].value
    
    def get_metric_history(self, name: str, duration: timedelta) -> List[Metric]:
        """Get metric history for a duration"""
        with self.lock:
            if name not in self.metrics:
                return []
            
            cutoff_time = datetime.now() - duration
            return [
                m for m in self.metrics[name]
                if m.timestamp >= cutoff_time
            ]
    
    def get_counter_value(self, name: str) -> float:
        """Get counter value"""
        return self.counters.get(name, 0.0)
    
    def get_histogram_stats(self, name: str) -> Dict[str, float]:
        """Get histogram statistics"""
        if name not in self.histograms or not self.histograms[name]:
            return {}
        
        values = self.histograms[name]
        return {
            'count': len(values),
            'min': min(values),
            'max': max(values),
            'mean': statistics.mean(values),
            'median': statistics.median(values),
            'std': statistics.stdev(values) if len(values) > 1 else 0.0,
            'p95': sorted(values)[int(len(values) * 0.95)] if values else 0.0,
            'p99': sorted(values)[int(len(values) * 0.99)] if values else 0.0
        }

class SystemMetricsCollector:
    """System metrics collector"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.logger = logging.getLogger("SystemMetricsCollector")
        self.running = False
        self.collection_thread = None
    
    def start(self):
        """Start system metrics collection"""
        if self.running:
            return
        
        self.running = True
        self.collection_thread = threading.Thread(target=self._collect_metrics, daemon=True)
        self.collection_thread.start()
        self.logger.info("System metrics collection started")
    
    def stop(self):
        """Stop system metrics collection"""
        self.running = False
        if self.collection_thread:
            self.collection_thread.join()
        self.logger.info("System metrics collection stopped")
    
    def _collect_metrics(self):
        """Collect system metrics"""
        while self.running:
            try:
                # CPU metrics
                cpu_percent = psutil.cpu_percent(interval=1)
                self.metrics_collector.record_metric(Metric(
                    name="system.cpu.usage",
                    value=cpu_percent,
                    timestamp=datetime.now(),
                    metric_type=MetricType.GAUGE
                ))
                
                # Memory metrics
                memory = psutil.virtual_memory()
                self.metrics_collector.record_metric(Metric(
                    name="system.memory.usage",
                    value=memory.percent,
                    timestamp=datetime.now(),
                    metric_type=MetricType.GAUGE
                ))
                
                self.metrics_collector.record_metric(Metric(
                    name="system.memory.available",
                    value=memory.available / (1024**3),  # GB
                    timestamp=datetime.now(),
                    metric_type=MetricType.GAUGE
                ))
                
                # Disk metrics
                disk = psutil.disk_usage('/')
                self.metrics_collector.record_metric(Metric(
                    name="system.disk.usage",
                    value=disk.percent,
                    timestamp=datetime.now(),
                    metric_type=MetricType.GAUGE
                ))
                
                # Network metrics
                network = psutil.net_io_counters()
                self.metrics_collector.record_metric(Metric(
                    name="system.network.bytes_sent",
                    value=network.bytes_sent,
                    timestamp=datetime.now(),
                    metric_type=MetricType.COUNTER
                ))
                
                self.metrics_collector.record_metric(Metric(
                    name="system.network.bytes_received",
                    value=network.bytes_recv,
                    timestamp=datetime.now(),
                    metric_type=MetricType.COUNTER
                ))
                
            except Exception as e:
                self.logger.error(f"Error collecting system metrics: {e}")
            
            time.sleep(10)  # Collect every 10 seconds

class AlertManager:
    """Alert management system"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.alert_rules: List[AlertRule] = []
        self.active_alerts: Dict[str, Alert] = {}
        self.alert_history: deque = deque(maxlen=1000)
        self.notification_channels: Dict[AlertChannel, Callable] = {}
        self.logger = logging.getLogger("AlertManager")
        
        # Setup default notification channels
        self._setup_default_channels()
    
    def _setup_default_channels(self):
        """Setup default notification channels"""
        self.notification_channels[AlertChannel.LOG] = self._log_notification
        self.notification_channels[AlertChannel.DASHBOARD] = self._dashboard_notification
    
    def add_alert_rule(self, rule: AlertRule):
        """Add alert rule"""
        self.alert_rules.append(rule)
        self.logger.info(f"Added alert rule: {rule.name}")
    
    def remove_alert_rule(self, rule_name: str):
        """Remove alert rule"""
        self.alert_rules = [rule for rule in self.alert_rules if rule.name != rule_name]
        self.logger.info(f"Removed alert rule: {rule_name}")
    
    def add_notification_channel(self, channel: AlertChannel, handler: Callable):
        """Add notification channel"""
        self.notification_channels[channel] = handler
        self.logger.info(f"Added notification channel: {channel.value}")
    
    def check_alerts(self):
        """Check all alert rules"""
        for rule in self.alert_rules:
            if not rule.enabled:
                continue
            
            try:
                self._check_alert_rule(rule)
            except Exception as e:
                self.logger.error(f"Error checking alert rule {rule.name}: {e}")
    
    def _check_alert_rule(self, rule: AlertRule):
        """Check a single alert rule"""
        metric_value = self.metrics_collector.get_metric_value(rule.metric_name)
        
        if metric_value is None:
            return
        
        # Evaluate condition
        condition_met = self._evaluate_condition(rule.condition, metric_value)
        
        if condition_met:
            # Check if alert is already active
            if rule.name in self.active_alerts:
                return
            
            # Create new alert
            alert = Alert(
                rule_name=rule.name,
                metric_name=rule.metric_name,
                value=metric_value,
                threshold=self._extract_threshold(rule.condition),
                severity=rule.severity,
                timestamp=datetime.now(),
                message=f"Alert {rule.name}: {rule.metric_name} = {metric_value} ({rule.condition})"
            )
            
            self.active_alerts[rule.name] = alert
            self.alert_history.append(alert)
            
            # Send notifications
            self._send_notifications(alert, rule.channels)
            
            self.logger.warning(f"Alert triggered: {alert.message}")
        
        else:
            # Resolve alert if it was active
            if rule.name in self.active_alerts:
                alert = self.active_alerts[rule.name]
                alert.resolved = True
                del self.active_alerts[rule.name]
                
                self.logger.info(f"Alert resolved: {rule.name}")
    
    def _evaluate_condition(self, condition: str, value: float) -> bool:
        """Evaluate alert condition"""
        try:
            # Simple condition evaluation (can be extended)
            if '>' in condition:
                parts = condition.split('>')
                threshold = float(parts[1].strip())
                return value > threshold
            elif '<' in condition:
                parts = condition.split('<')
                threshold = float(parts[1].strip())
                return value < threshold
            elif '>=' in condition:
                parts = condition.split('>=')
                threshold = float(parts[1].strip())
                return value >= threshold
            elif '<=' in condition:
                parts = condition.split('<=')
                threshold = float(parts[1].strip())
                return value <= threshold
            elif '==' in condition:
                parts = condition.split('==')
                threshold = float(parts[1].strip())
                return value == threshold
            
            return False
        except Exception as e:
            self.logger.error(f"Error evaluating condition '{condition}': {e}")
            return False
    
    def _extract_threshold(self, condition: str) -> float:
        """Extract threshold value from condition"""
        try:
            for op in ['>', '<', '>=', '<=', '==']:
                if op in condition:
                    return float(condition.split(op)[1].strip())
            return 0.0
        except:
            return 0.0
    
    def _send_notifications(self, alert: Alert, channels: List[AlertChannel]):
        """Send notifications to specified channels"""
        for channel in channels:
            if channel in self.notification_channels:
                try:
                    self.notification_channels[channel](alert)
                except Exception as e:
                    self.logger.error(f"Error sending notification via {channel.value}: {e}")
    
    def _log_notification(self, alert: Alert):
        """Log notification handler"""
        log_level = {
            AlertSeverity.INFO: logging.INFO,
            AlertSeverity.WARNING: logging.WARNING,
            AlertSeverity.ERROR: logging.ERROR,
            AlertSeverity.CRITICAL: logging.CRITICAL
        }.get(alert.severity, logging.WARNING)
        
        self.logger.log(log_level, f"ALERT: {alert.message}")
    
    def _dashboard_notification(self, alert: Alert):
        """Dashboard notification handler"""
        # This would integrate with a dashboard system
        pass

class TradingMetricsCollector:
    """Trading-specific metrics collector"""
    
    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.logger = logging.getLogger("TradingMetricsCollector")
    
    def record_trade(self, symbol: str, side: str, quantity: float, price: float, timestamp: datetime = None):
        """Record trade metrics"""
        if timestamp is None:
            timestamp = datetime.now()
        
        # Trade count
        self.metrics_collector.record_metric(Metric(
            name="trading.trades.count",
            value=1,
            timestamp=timestamp,
            labels={"symbol": symbol, "side": side},
            metric_type=MetricType.COUNTER
        ))
        
        # Trade value
        trade_value = quantity * price
        self.metrics_collector.record_metric(Metric(
            name="trading.trades.value",
            value=trade_value,
            timestamp=timestamp,
            labels={"symbol": symbol, "side": side},
            metric_type=MetricType.COUNTER
        ))
        
        # Price metrics
        self.metrics_collector.record_metric(Metric(
            name="trading.price",
            value=price,
            timestamp=timestamp,
            labels={"symbol": symbol},
            metric_type=MetricType.GAUGE
        ))
    
    def record_strategy_performance(self, strategy_name: str, pnl: float, timestamp: datetime = None):
        """Record strategy performance metrics"""
        if timestamp is None:
            timestamp = datetime.now()
        
        self.metrics_collector.record_metric(Metric(
            name="trading.strategy.pnl",
            value=pnl,
            timestamp=timestamp,
            labels={"strategy": strategy_name},
            metric_type=MetricType.GAUGE
        ))
    
    def record_order_execution(self, symbol: str, order_type: str, execution_time_ms: float, timestamp: datetime = None):
        """Record order execution metrics"""
        if timestamp is None:
            timestamp = datetime.now()
        
        self.metrics_collector.record_metric(Metric(
            name="trading.orders.execution_time",
            value=execution_time_ms,
            timestamp=timestamp,
            labels={"symbol": symbol, "type": order_type},
            metric_type=MetricType.HISTOGRAM
        ))

class MonitoringDashboard:
    """Monitoring dashboard"""
    
    def __init__(self, metrics_collector: MetricsCollector, alert_manager: AlertManager):
        self.metrics_collector = metrics_collector
        self.alert_manager = alert_manager
        self.logger = logging.getLogger("MonitoringDashboard")
    
    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get dashboard data"""
        return {
            'metrics': self._get_metrics_summary(),
            'alerts': self._get_alerts_summary(),
            'system_health': self._get_system_health(),
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_metrics_summary(self) -> Dict[str, Any]:
        """Get metrics summary"""
        summary = {}
        
        # Get all metric names
        metric_names = list(self.metrics_collector.metrics.keys())
        
        for name in metric_names:
            current_value = self.metrics_collector.get_metric_value(name)
            if current_value is not None:
                summary[name] = {
                    'current_value': current_value,
                    'history_count': len(self.metrics_collector.metrics[name])
                }
        
        return summary
    
    def _get_alerts_summary(self) -> Dict[str, Any]:
        """Get alerts summary"""
        return {
            'active_alerts': len(self.alert_manager.active_alerts),
            'total_rules': len(self.alert_manager.alert_rules),
            'recent_alerts': [
                {
                    'rule_name': alert.rule_name,
                    'message': alert.message,
                    'severity': alert.severity.value,
                    'timestamp': alert.timestamp.isoformat()
                }
                for alert in list(self.alert_manager.alert_history)[-10:]
            ]
        }
    
    def _get_system_health(self) -> Dict[str, Any]:
        """Get system health status"""
        cpu_usage = self.metrics_collector.get_metric_value("system.cpu.usage", {})
        memory_usage = self.metrics_collector.get_metric_value("system.memory.usage", {})
        disk_usage = self.metrics_collector.get_metric_value("system.disk.usage", {})
        
        health_score = 100
        issues = []
        
        if cpu_usage and cpu_usage > 80:
            health_score -= 20
            issues.append("High CPU usage")
        
        if memory_usage and memory_usage > 80:
            health_score -= 20
            issues.append("High memory usage")
        
        if disk_usage and disk_usage > 90:
            health_score -= 30
            issues.append("High disk usage")
        
        return {
            'health_score': max(0, health_score),
            'issues': issues,
            'cpu_usage': cpu_usage,
            'memory_usage': memory_usage,
            'disk_usage': disk_usage
        }

# Global monitoring system
metrics_collector = MetricsCollector()
system_metrics_collector = SystemMetricsCollector(metrics_collector)
alert_manager = AlertManager(metrics_collector)
trading_metrics_collector = TradingMetricsCollector(metrics_collector)
monitoring_dashboard = MonitoringDashboard(metrics_collector, alert_manager)

def get_metrics_collector() -> MetricsCollector:
    """Get global metrics collector"""
    return metrics_collector

def get_alert_manager() -> AlertManager:
    """Get global alert manager"""
    return alert_manager

def get_trading_metrics_collector() -> TradingMetricsCollector:
    """Get trading metrics collector"""
    return trading_metrics_collector

def get_monitoring_dashboard() -> MonitoringDashboard:
    """Get monitoring dashboard"""
    return monitoring_dashboard

