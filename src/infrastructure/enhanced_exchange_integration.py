# Enhanced Exchange Integration Framework
# Comprehensive exchange integration supporting CEX, DEX, traditional finance, and forex exchanges

import asyncio
import aiohttp
import ccxt
import ccxt.async_support as ccxt_async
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
import websockets
import ssl
from urllib.parse import urljoin, urlparse
import hashlib
import hmac
import base64
from decimal import Decimal, ROUND_DOWN
import numpy as np
import pandas as pd

# Import enhanced logging system
from ..infrastructure.logging_system import get_logger, log_function_calls, log_performance, LogLevel, AlertType, Alert

warnings.filterwarnings('ignore')

class ExchangeType(Enum):
    """Exchange types"""
    CEX = "CEX"  # Centralized Exchange
    DEX = "DEX"  # Decentralized Exchange
    TRADITIONAL = "TRADITIONAL"  # Traditional Finance
    FOREX = "FOREX"  # Forex Exchange
    COMMODITY = "COMMODITY"  # Commodity Exchange

class OrderSide(Enum):
    """Order sides"""
    BUY = "buy"
    SELL = "sell"

class OrderType(Enum):
    """Order types"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"

class OrderStatus(Enum):
    """Order statuses"""
    PENDING = "pending"
    OPEN = "open"
    CLOSED = "closed"
    CANCELED = "canceled"
    REJECTED = "rejected"
    EXPIRED = "expired"

@dataclass
class ExchangeConfig:
    """Exchange configuration"""
    name: str
    exchange_type: ExchangeType
    api_key: str = ""
    secret_key: str = ""
    passphrase: str = ""  # For some exchanges like Coinbase
    sandbox: bool = False
    rate_limit: int = 1200  # requests per minute
    timeout: int = 30000  # milliseconds
    enable_rate_limit: bool = True
    enable_proxy: bool = False
    proxy_url: str = ""
    enable_testnet: bool = False
    testnet_url: str = ""
    
    # Advanced settings
    enable_websocket: bool = True
    websocket_url: str = ""
    enable_futures: bool = False
    enable_margin: bool = False
    enable_options: bool = False
    
    # Risk management
    max_position_size: float = 10000.0
    max_daily_volume: float = 100000.0
    enable_auto_reconnect: bool = True
    reconnect_attempts: int = 5
    reconnect_delay: float = 5.0
    
    # Monitoring
    enable_monitoring: bool = True
    monitoring_interval: float = 60.0
    alert_thresholds: Dict[str, float] = field(default_factory=dict)
    
    def validate(self) -> bool:
        """Validate exchange configuration"""
        if not self.name:
            raise ValueError("Exchange name is required")
        
        if self.rate_limit <= 0:
            raise ValueError("Rate limit must be positive")
        
        if self.timeout <= 0:
            raise ValueError("Timeout must be positive")
        
        return True

@dataclass
class Order:
    """Order representation"""
    id: str
    symbol: str
    side: OrderSide
    type: OrderType
    amount: float
    price: Optional[float] = None
    stop_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    timestamp: datetime = field(default_factory=datetime.now)
    filled_amount: float = 0.0
    remaining_amount: float = 0.0
    average_price: Optional[float] = None
    fees: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Trade:
    """Trade representation"""
    id: str
    order_id: str
    symbol: str
    side: OrderSide
    amount: float
    price: float
    timestamp: datetime
    fees: Dict[str, float] = field(default_factory=dict)
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class Balance:
    """Balance representation"""
    currency: str
    free: float
    used: float
    total: float
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class Ticker:
    """Ticker representation"""
    symbol: str
    bid: Optional[float] = None
    ask: Optional[float] = None
    last: Optional[float] = None
    high: Optional[float] = None
    low: Optional[float] = None
    volume: Optional[float] = None
    timestamp: datetime = field(default_factory=datetime.now)

@dataclass
class OrderBook:
    """Order book representation"""
    symbol: str
    bids: List[Tuple[float, float]] = field(default_factory=list)
    asks: List[Tuple[float, float]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)

class ExchangeError(Exception):
    """Base exchange error"""
    pass

class ExchangeConnectionError(ExchangeError):
    """Exchange connection error"""
    pass

class ExchangeAuthenticationError(ExchangeError):
    """Exchange authentication error"""
    pass

class ExchangeRateLimitError(ExchangeError):
    """Exchange rate limit error"""
    pass

class ExchangeInsufficientFundsError(ExchangeError):
    """Exchange insufficient funds error"""
    pass

class ExchangeOrderError(ExchangeError):
    """Exchange order error"""
    pass

class BaseExchange(ABC):
    """Base exchange class with common functionality"""
    
    def __init__(self, config: ExchangeConfig):
        self.config = config
        self.config.validate()
        
        # Initialize logging
        self.logger = get_logger(f"Exchange_{self.config.name}")
        
        # Exchange state
        self.connected = False
        self.last_ping = None
        self.connection_attempts = 0
        
        # Rate limiting
        self.rate_limiter = RateLimiter(self.config.rate_limit)
        
        # WebSocket management
        self.websocket = None
        self.websocket_task = None
        self.websocket_callbacks = {}
        
        # Order management
        self.orders = {}
        self.trades = {}
        self.balances = {}
        
        # Monitoring
        self.monitoring_task = None
        self.monitoring_active = False
        
        # Thread safety
        self.lock = threading.RLock()
        
        self.logger.info(f"Exchange {self.config.name} initialized")
    
    @abstractmethod
    async def connect(self) -> bool:
        """Connect to exchange"""
        pass
    
    @abstractmethod
    async def disconnect(self):
        """Disconnect from exchange"""
        pass
    
    @abstractmethod
    async def get_balance(self, currency: str = None) -> Union[Balance, Dict[str, Balance]]:
        """Get account balance"""
        pass
    
    @abstractmethod
    async def get_ticker(self, symbol: str) -> Ticker:
        """Get ticker for symbol"""
        pass
    
    @abstractmethod
    async def get_order_book(self, symbol: str, limit: int = 100) -> OrderBook:
        """Get order book for symbol"""
        pass
    
    @abstractmethod
    async def create_order(self, symbol: str, side: OrderSide, type: OrderType, 
                          amount: float, price: Optional[float] = None, 
                          stop_price: Optional[float] = None) -> Order:
        """Create order"""
        pass
    
    @abstractmethod
    async def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        pass
    
    @abstractmethod
    async def get_order(self, order_id: str) -> Order:
        """Get order by ID"""
        pass
    
    @abstractmethod
    async def get_orders(self, symbol: str = None, status: OrderStatus = None) -> List[Order]:
        """Get orders"""
        pass
    
    @abstractmethod
    async def get_trades(self, symbol: str = None, limit: int = 100) -> List[Trade]:
        """Get trades"""
        pass
    
    @abstractmethod
    async def get_symbols(self) -> List[str]:
        """Get available symbols"""
        pass
    
    @abstractmethod
    async def get_markets(self) -> Dict[str, Any]:
        """Get market information"""
        pass
    
    def start_monitoring(self):
        """Start exchange monitoring"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitoring_task = asyncio.create_task(self._monitoring_loop())
        self.logger.info(f"Exchange monitoring started for {self.config.name}")
    
    def stop_monitoring(self):
        """Stop exchange monitoring"""
        self.monitoring_active = False
        if self.monitoring_task:
            self.monitoring_task.cancel()
        self.logger.info(f"Exchange monitoring stopped for {self.config.name}")
    
    async def _monitoring_loop(self):
        """Exchange monitoring loop"""
        while self.monitoring_active:
            try:
                # Check connection
                await self._check_connection()
                
                # Check rate limits
                await self._check_rate_limits()
                
                # Check balances
                await self._check_balances()
                
                # Check orders
                await self._check_orders()
                
                # Sleep for monitoring interval
                await asyncio.sleep(self.config.monitoring_interval)
                
            except Exception as e:
                self.logger.error(f"Monitoring error: {e}")
                await asyncio.sleep(self.config.monitoring_interval)
    
    async def _check_connection(self):
        """Check exchange connection"""
        try:
            if not self.connected:
                await self.connect()
            else:
                # Ping exchange
                await self._ping()
                
        except Exception as e:
            self.logger.error(f"Connection check failed: {e}")
            self.connected = False
    
    async def _ping(self):
        """Ping exchange"""
        # Placeholder for ping implementation
        self.last_ping = datetime.now()
    
    async def _check_rate_limits(self):
        """Check rate limits"""
        try:
            if self.rate_limiter.is_rate_limited():
                self.logger.warning("Rate limit exceeded")
                await self._handle_rate_limit()
                
        except Exception as e:
            self.logger.error(f"Rate limit check failed: {e}")
    
    async def _handle_rate_limit(self):
        """Handle rate limit exceeded"""
        try:
            # Wait for rate limit reset
            wait_time = self.rate_limiter.get_reset_time()
            if wait_time > 0:
                self.logger.info(f"Waiting {wait_time} seconds for rate limit reset")
                await asyncio.sleep(wait_time)
                
        except Exception as e:
            self.logger.error(f"Rate limit handling failed: {e}")
    
    async def _check_balances(self):
        """Check account balances"""
        try:
            balances = await self.get_balance()
            
            # Check for low balances
            if isinstance(balances, dict):
                for currency, balance in balances.items():
                    if balance.free < 0.01:  # Configurable threshold
                        self.logger.warning(f"Low balance for {currency}: {balance.free}")
            elif isinstance(balances, Balance):
                if balances.free < 0.01:
                    self.logger.warning(f"Low balance for {balances.currency}: {balances.free}")
                    
        except Exception as e:
            self.logger.error(f"Balance check failed: {e}")
    
    async def _check_orders(self):
        """Check open orders"""
        try:
            orders = await self.get_orders(status=OrderStatus.OPEN)
            
            # Check for stale orders
            stale_threshold = datetime.now() - timedelta(hours=24)
            for order in orders:
                if order.timestamp < stale_threshold:
                    self.logger.warning(f"Stale order detected: {order.id}")
                    
        except Exception as e:
            self.logger.error(f"Order check failed: {e}")
    
    def add_websocket_callback(self, event: str, callback: Callable):
        """Add WebSocket event callback"""
        if event not in self.websocket_callbacks:
            self.websocket_callbacks[event] = []
        self.websocket_callbacks[event].append(callback)
    
    async def _handle_websocket_message(self, message: Dict[str, Any]):
        """Handle WebSocket message"""
        try:
            event = message.get('event', 'unknown')
            
            if event in self.websocket_callbacks:
                for callback in self.websocket_callbacks[event]:
                    try:
                        await callback(message)
                    except Exception as e:
                        self.logger.error(f"WebSocket callback error: {e}")
                        
        except Exception as e:
            self.logger.error(f"WebSocket message handling failed: {e}")
    
    async def __aenter__(self):
        """Async context manager entry"""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.disconnect()
        if exc_type:
            self.logger.error(f"Exchange exited with error: {exc_val}")

class RateLimiter:
    """Rate limiter for exchange API calls"""
    
    def __init__(self, requests_per_minute: int):
        self.requests_per_minute = requests_per_minute
        self.requests = deque()
        self.lock = threading.Lock()
    
    def is_rate_limited(self) -> bool:
        """Check if rate limited"""
        with self.lock:
            now = time.time()
            
            # Remove old requests
            while self.requests and self.requests[0] < now - 60:
                self.requests.popleft()
            
            # Check if limit exceeded
            return len(self.requests) >= self.requests_per_minute
    
    def wait_if_needed(self):
        """Wait if rate limited"""
        if self.is_rate_limited():
            wait_time = self.get_reset_time()
            if wait_time > 0:
                time.sleep(wait_time)
    
    def get_reset_time(self) -> float:
        """Get time until rate limit resets"""
        with self.lock:
            if not self.requests:
                return 0.0
            
            oldest_request = self.requests[0]
            reset_time = oldest_request + 60 - time.time()
            return max(0.0, reset_time)
    
    def record_request(self):
        """Record API request"""
        with self.lock:
            self.requests.append(time.time())

class CCXTExchange(BaseExchange):
    """CCXT-based exchange implementation"""
    
    def __init__(self, config: ExchangeConfig):
        super().__init__(config)
        
        # Initialize CCXT exchange
        exchange_class = getattr(ccxt_async, config.name.lower(), None)
        if not exchange_class:
            raise ValueError(f"Unsupported exchange: {config.name}")
        
        self.exchange = exchange_class({
            'apiKey': config.api_key,
            'secret': config.secret_key,
            'passphrase': config.passphrase,
            'sandbox': config.sandbox,
            'rateLimit': config.timeout,
            'enableRateLimit': config.enable_rate_limit,
            'timeout': config.timeout,
        })
        
        # Set testnet if enabled
        if config.enable_testnet and config.testnet_url:
            self.exchange.urls['api'] = config.testnet_url
    
    async def connect(self) -> bool:
        """Connect to exchange"""
        try:
            # Load markets
            await self.exchange.load_markets()
            
            # Test connection
            if self.config.api_key and self.config.secret_key:
                await self.exchange.fetch_balance()
            
            self.connected = True
            self.connection_attempts = 0
            self.logger.info(f"Connected to {self.config.name}")
            
            return True
            
        except Exception as e:
            self.connection_attempts += 1
            self.logger.error(f"Connection failed: {e}")
            
            if self.config.enable_auto_reconnect and self.connection_attempts < self.config.reconnect_attempts:
                await asyncio.sleep(self.config.reconnect_delay)
                return await self.connect()
            
            raise ExchangeConnectionError(f"Failed to connect to {self.config.name}: {e}")
    
    async def disconnect(self):
        """Disconnect from exchange"""
        try:
            if self.exchange:
                await self.exchange.close()
            
            self.connected = False
            self.logger.info(f"Disconnected from {self.config.name}")
            
        except Exception as e:
            self.logger.error(f"Disconnect error: {e}")
    
    async def get_balance(self, currency: str = None) -> Union[Balance, Dict[str, Balance]]:
        """Get account balance"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            balance_data = await self.exchange.fetch_balance()
            
            if currency:
                return Balance(
                    currency=currency,
                    free=balance_data.get(currency, {}).get('free', 0.0),
                    used=balance_data.get(currency, {}).get('used', 0.0),
                    total=balance_data.get(currency, {}).get('total', 0.0)
                )
            else:
                balances = {}
                for curr, data in balance_data.items():
                    if isinstance(data, dict) and 'free' in data:
                        balances[curr] = Balance(
                            currency=curr,
                            free=data.get('free', 0.0),
                            used=data.get('used', 0.0),
                            total=data.get('total', 0.0)
                        )
                return balances
                
        except Exception as e:
            self.logger.error(f"Error getting balance: {e}")
            raise ExchangeError(f"Failed to get balance: {e}")
    
    async def get_ticker(self, symbol: str) -> Ticker:
        """Get ticker for symbol"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            ticker_data = await self.exchange.fetch_ticker(symbol)
            
            return Ticker(
                symbol=symbol,
                bid=ticker_data.get('bid'),
                ask=ticker_data.get('ask'),
                last=ticker_data.get('last'),
                high=ticker_data.get('high'),
                low=ticker_data.get('low'),
                volume=ticker_data.get('baseVolume'),
                timestamp=datetime.fromtimestamp(ticker_data.get('timestamp', time.time()) / 1000)
            )
            
        except Exception as e:
            self.logger.error(f"Error getting ticker: {e}")
            raise ExchangeError(f"Failed to get ticker for {symbol}: {e}")
    
    async def get_order_book(self, symbol: str, limit: int = 100) -> OrderBook:
        """Get order book for symbol"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            orderbook_data = await self.exchange.fetch_order_book(symbol, limit)
            
            return OrderBook(
                symbol=symbol,
                bids=orderbook_data.get('bids', []),
                asks=orderbook_data.get('asks', []),
                timestamp=datetime.fromtimestamp(orderbook_data.get('timestamp', time.time()) / 1000)
            )
            
        except Exception as e:
            self.logger.error(f"Error getting order book: {e}")
            raise ExchangeError(f"Failed to get order book for {symbol}: {e}")
    
    async def create_order(self, symbol: str, side: OrderSide, type: OrderType, 
                          amount: float, price: Optional[float] = None, 
                          stop_price: Optional[float] = None) -> Order:
        """Create order"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            # Convert to CCXT format
            ccxt_side = side.value
            ccxt_type = type.value
            
            # Create order
            order_data = await self.exchange.create_order(
                symbol, ccxt_type, ccxt_side, amount, price
            )
            
            # Convert to our Order format
            order = Order(
                id=order_data['id'],
                symbol=symbol,
                side=side,
                type=type,
                amount=amount,
                price=price,
                stop_price=stop_price,
                status=OrderStatus(order_data.get('status', 'pending')),
                timestamp=datetime.fromtimestamp(order_data.get('timestamp', time.time()) / 1000),
                filled_amount=order_data.get('filled', 0.0),
                remaining_amount=order_data.get('remaining', amount),
                average_price=order_data.get('average'),
                fees=order_data.get('fees', {}),
                metadata=order_data
            )
            
            # Store order
            self.orders[order.id] = order
            
            self.logger.info(f"Order created: {order.id}")
            return order
            
        except Exception as e:
            self.logger.error(f"Error creating order: {e}")
            raise ExchangeOrderError(f"Failed to create order: {e}")
    
    async def cancel_order(self, order_id: str) -> bool:
        """Cancel order"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            await self.exchange.cancel_order(order_id)
            
            # Update order status
            if order_id in self.orders:
                self.orders[order_id].status = OrderStatus.CANCELED
            
            self.logger.info(f"Order cancelled: {order_id}")
            return True
            
        except Exception as e:
            self.logger.error(f"Error cancelling order: {e}")
            raise ExchangeOrderError(f"Failed to cancel order {order_id}: {e}")
    
    async def get_order(self, order_id: str) -> Order:
        """Get order by ID"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            order_data = await self.exchange.fetch_order(order_id)
            
            # Convert to our Order format
            order = Order(
                id=order_data['id'],
                symbol=order_data['symbol'],
                side=OrderSide(order_data['side']),
                type=OrderType(order_data['type']),
                amount=order_data['amount'],
                price=order_data.get('price'),
                status=OrderStatus(order_data.get('status', 'pending')),
                timestamp=datetime.fromtimestamp(order_data.get('timestamp', time.time()) / 1000),
                filled_amount=order_data.get('filled', 0.0),
                remaining_amount=order_data.get('remaining', order_data['amount']),
                average_price=order_data.get('average'),
                fees=order_data.get('fees', {}),
                metadata=order_data
            )
            
            # Update stored order
            self.orders[order.id] = order
            
            return order
            
        except Exception as e:
            self.logger.error(f"Error getting order: {e}")
            raise ExchangeOrderError(f"Failed to get order {order_id}: {e}")
    
    async def get_orders(self, symbol: str = None, status: OrderStatus = None) -> List[Order]:
        """Get orders"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            orders_data = await self.exchange.fetch_orders(symbol)
            
            orders = []
            for order_data in orders_data:
                order = Order(
                    id=order_data['id'],
                    symbol=order_data['symbol'],
                    side=OrderSide(order_data['side']),
                    type=OrderType(order_data['type']),
                    amount=order_data['amount'],
                    price=order_data.get('price'),
                    status=OrderStatus(order_data.get('status', 'pending')),
                    timestamp=datetime.fromtimestamp(order_data.get('timestamp', time.time()) / 1000),
                    filled_amount=order_data.get('filled', 0.0),
                    remaining_amount=order_data.get('remaining', order_data['amount']),
                    average_price=order_data.get('average'),
                    fees=order_data.get('fees', {}),
                    metadata=order_data
                )
                
                # Filter by status if specified
                if status is None or order.status == status:
                    orders.append(order)
            
            return orders
            
        except Exception as e:
            self.logger.error(f"Error getting orders: {e}")
            raise ExchangeOrderError(f"Failed to get orders: {e}")
    
    async def get_trades(self, symbol: str = None, limit: int = 100) -> List[Trade]:
        """Get trades"""
        try:
            self.rate_limiter.wait_if_needed()
            self.rate_limiter.record_request()
            
            trades_data = await self.exchange.fetch_my_trades(symbol, limit=limit)
            
            trades = []
            for trade_data in trades_data:
                trade = Trade(
                    id=trade_data['id'],
                    order_id=trade_data.get('order'),
                    symbol=trade_data['symbol'],
                    side=OrderSide(trade_data['side']),
                    amount=trade_data['amount'],
                    price=trade_data['price'],
                    timestamp=datetime.fromtimestamp(trade_data.get('timestamp', time.time()) / 1000),
                    fees=trade_data.get('fees', {}),
                    metadata=trade_data
                )
                trades.append(trade)
            
            return trades
            
        except Exception as e:
            self.logger.error(f"Error getting trades: {e}")
            raise ExchangeError(f"Failed to get trades: {e}")
    
    async def get_symbols(self) -> List[str]:
        """Get available symbols"""
        try:
            markets = await self.exchange.load_markets()
            return list(markets.keys())
            
        except Exception as e:
            self.logger.error(f"Error getting symbols: {e}")
            raise ExchangeError(f"Failed to get symbols: {e}")
    
    async def get_markets(self) -> Dict[str, Any]:
        """Get market information"""
        try:
            return await self.exchange.load_markets()
            
        except Exception as e:
            self.logger.error(f"Error getting markets: {e}")
            raise ExchangeError(f"Failed to get markets: {e}")

class ExchangeManager:
    """Exchange manager for multiple exchanges"""
    
    def __init__(self):
        self.exchanges = {}
        self.logger = get_logger("ExchangeManager")
    
    def add_exchange(self, config: ExchangeConfig) -> BaseExchange:
        """Add exchange to manager"""
        try:
            if config.exchange_type == ExchangeType.CEX:
                exchange = CCXTExchange(config)
            else:
                raise ValueError(f"Unsupported exchange type: {config.exchange_type}")
            
            self.exchanges[config.name] = exchange
            self.logger.info(f"Exchange {config.name} added to manager")
            
            return exchange
            
        except Exception as e:
            self.logger.error(f"Error adding exchange: {e}")
            raise
    
    def get_exchange(self, name: str) -> Optional[BaseExchange]:
        """Get exchange by name"""
        return self.exchanges.get(name)
    
    def remove_exchange(self, name: str):
        """Remove exchange from manager"""
        if name in self.exchanges:
            del self.exchanges[name]
            self.logger.info(f"Exchange {name} removed from manager")
    
    async def connect_all(self):
        """Connect to all exchanges"""
        for name, exchange in self.exchanges.items():
            try:
                await exchange.connect()
            except Exception as e:
                self.logger.error(f"Failed to connect to {name}: {e}")
    
    async def disconnect_all(self):
        """Disconnect from all exchanges"""
        for name, exchange in self.exchanges.items():
            try:
                await exchange.disconnect()
            except Exception as e:
                self.logger.error(f"Failed to disconnect from {name}: {e}")
    
    def start_monitoring_all(self):
        """Start monitoring for all exchanges"""
        for exchange in self.exchanges.values():
            exchange.start_monitoring()
    
    def stop_monitoring_all(self):
        """Stop monitoring for all exchanges"""
        for exchange in self.exchanges.values():
            exchange.stop_monitoring()

# Exchange factory
class ExchangeFactory:
    """Factory for creating exchanges"""
    
    @staticmethod
    def create_exchange(config: ExchangeConfig) -> BaseExchange:
        """Create exchange based on configuration"""
        if config.exchange_type == ExchangeType.CEX:
            return CCXTExchange(config)
        else:
            raise ValueError(f"Unsupported exchange type: {config.exchange_type}")

# Export main classes
__all__ = [
    'BaseExchange',
    'CCXTExchange',
    'ExchangeManager',
    'ExchangeFactory',
    'ExchangeConfig',
    'ExchangeType',
    'OrderSide',
    'OrderType',
    'OrderStatus',
    'Order',
    'Trade',
    'Balance',
    'Ticker',
    'OrderBook',
    'ExchangeError',
    'ExchangeConnectionError',
    'ExchangeAuthenticationError',
    'ExchangeRateLimitError',
    'ExchangeInsufficientFundsError',
    'ExchangeOrderError',
    'RateLimiter'
]
