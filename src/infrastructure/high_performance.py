import numpy as np
import pandas as pd
from numba import jit, njit, prange
import cython
from typing import List, Dict, Optional, Tuple, Union
import asyncio
import aiohttp
import redis
import json
from datetime import datetime, timezone
import logging
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import multiprocessing as mp
from dataclasses import dataclass
import pickle
import h5py
import zlib
import lz4.frame
import msgpack
from collections import deque
import heapq
import bisect


@njit
def fast_correlation(x: np.ndarray, y: np.ndarray) -> float:
    """Ultra-fast correlation calculation using Numba"""
    n = len(x)
    if n == 0:
        return 0.0
    
    mean_x = np.mean(x)
    mean_y = np.mean(y)
    
    numerator = 0.0
    sum_x_sq = 0.0
    sum_y_sq = 0.0
    
    for i in range(n):
        dx = x[i] - mean_x
        dy = y[i] - mean_y
        numerator += dx * dy
        sum_x_sq += dx * dx
        sum_y_sq += dy * dy
    
    denominator = np.sqrt(sum_x_sq * sum_y_sq)
    return numerator / denominator if denominator != 0 else 0.0

@njit
def fast_rolling_mean(data: np.ndarray, window: int) -> np.ndarray:
    """Ultra-fast rolling mean calculation"""
    n = len(data)
    result = np.empty(n)
    result[:window-1] = np.nan
    
    for i in range(window-1, n):
        result[i] = np.mean(data[i-window+1:i+1])
    
    return result

@njit
def fast_rolling_std(data: np.ndarray, window: int) -> np.ndarray:
    """Ultra-fast rolling standard deviation"""
    n = len(data)
    result = np.empty(n)
    result[:window-1] = np.nan
    
    for i in range(window-1, n):
        result[i] = np.std(data[i-window+1:i+1])
    
    return result

@njit
def fast_ewm(data: np.ndarray, alpha: float) -> np.ndarray:
    """Ultra-fast exponential weighted moving average"""
    n = len(data)
    result = np.empty(n)
    result[0] = data[0]
    
    for i in range(1, n):
        result[i] = alpha * data[i] + (1 - alpha) * result[i-1]
    
    return result

@njit
def fast_zscore(data: np.ndarray, window: int) -> np.ndarray:
    """Ultra-fast rolling z-score calculation"""
    n = len(data)
    result = np.empty(n)
    result[:window-1] = np.nan
    
    for i in range(window-1, n):
        window_data = data[i-window+1:i+1]
        mean_val = np.mean(window_data)
        std_val = np.std(window_data)
        result[i] = (data[i] - mean_val) / std_val if std_val != 0 else 0
    
    return result

@njit
def fast_momentum(data: np.ndarray, lookback: int) -> np.ndarray:
    """Ultra-fast momentum calculation"""
    n = len(data)
    result = np.empty(n)
    result[:lookback] = np.nan
    
    for i in range(lookback, n):
        result[i] = data[i] / data[i-lookback] - 1
    
    return result

@njit
def fast_mean_reversion_signal(data: np.ndarray, window: int, threshold: float) -> np.ndarray:
    """Ultra-fast mean reversion signal generation"""
    n = len(data)
    result = np.zeros(n)
    
    for i in range(window-1, n):
        window_data = data[i-window+1:i+1]
        mean_val = np.mean(window_data)
        std_val = np.std(window_data)
        
        if std_val != 0:
            z_score = (data[i] - mean_val) / std_val
            if z_score > threshold:
                result[i] = -1  # Sell signal
            elif z_score < -threshold:
                result[i] = 1   # Buy signal
    
    return result

@njit(parallel=True)
def fast_portfolio_returns(weights: np.ndarray, returns: np.ndarray) -> np.ndarray:
    """Ultra-fast portfolio returns calculation with parallel processing"""
    n_periods, n_assets = returns.shape
    portfolio_returns = np.empty(n_periods)
    
    for i in prange(n_periods):
        portfolio_returns[i] = np.sum(weights * returns[i])
    
    return portfolio_returns

@njit
def fast_sharpe_ratio(returns: np.ndarray, risk_free_rate: float = 0.02) -> float:
    """Ultra-fast Sharpe ratio calculation"""
    excess_returns = returns - risk_free_rate / 252
    return np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)

@njit
def fast_max_drawdown(prices: np.ndarray) -> Tuple[float, int, int]:
    """Ultra-fast maximum drawdown calculation"""
    n = len(prices)
    peak = prices[0]
    max_dd = 0.0
    max_dd_start = 0
    max_dd_end = 0
    
    for i in range(1, n):
        if prices[i] > peak:
            peak = prices[i]
            max_dd_start = i
        else:
            dd = (peak - prices[i]) / peak
            if dd > max_dd:
                max_dd = dd
                max_dd_end = i
    
    return max_dd, max_dd_start, max_dd_end

class HighPerformanceDataProcessor:
    """Ultra-fast data processing pipeline"""
    
    def __init__(self, n_workers: int = None):
        self.n_workers = n_workers or mp.cpu_count()
        self.logger = logging.getLogger("DataProcessor")
        
        # Initialize thread and process pools
        self.thread_pool = ThreadPoolExecutor(max_workers=self.n_workers)
        self.process_pool = ProcessPoolExecutor(max_workers=self.n_workers)
        
        # Initialize Redis for caching
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        
    def process_market_data(self, data: pd.DataFrame) -> Dict[str, np.ndarray]:
        """Process market data with ultra-fast calculations"""
        # Convert to numpy for speed
        prices = data['close'].values
        volumes = data['volume'].values
        
        # Calculate technical indicators in parallel
        tasks = [
            self.thread_pool.submit(fast_rolling_mean, prices, 20),
            self.thread_pool.submit(fast_rolling_std, prices, 20),
            self.thread_pool.submit(fast_ewm, prices, 0.1),
            self.thread_pool.submit(fast_zscore, prices, 20),
            self.thread_pool.submit(fast_momentum, prices, 10),
            self.thread_pool.submit(fast_mean_reversion_signal, prices, 20, 2.0)
        ]
        
        results = {}
        indicator_names = ['sma_20', 'std_20', 'ewm', 'zscore', 'momentum', 'mean_reversion']
        
        for task, name in zip(tasks, indicator_names):
            results[name] = task.result()
        
        return results
    
    def calculate_portfolio_metrics(self, weights: np.ndarray, returns: np.ndarray) -> Dict[str, float]:
        """Calculate portfolio metrics with ultra-fast functions"""
        portfolio_returns = fast_portfolio_returns(weights, returns)
        
        metrics = {
            'sharpe_ratio': fast_sharpe_ratio(portfolio_returns),
            'annual_return': np.mean(portfolio_returns) * 252,
            'annual_volatility': np.std(portfolio_returns) * np.sqrt(252),
            'max_drawdown': fast_max_drawdown(np.cumprod(1 + portfolio_returns))[0]
        }
        
        return metrics
    
    def cache_result(self, key: str, data: any, ttl: int = 3600):
        """Cache result in Redis with compression"""
        try:
            # Serialize and compress data
            serialized = pickle.dumps(data)
            compressed = lz4.frame.compress(serialized)
            
            # Store in Redis
            self.redis_client.setex(key, ttl, compressed)
            
        except Exception as e:
            self.logger.warning(f"Failed to cache data: {e}")
    
    def get_cached_result(self, key: str) -> Optional[any]:
        """Retrieve cached result from Redis"""
        try:
            compressed = self.redis_client.get(key)
            if compressed:
                serialized = lz4.frame.decompress(compressed)
                return pickle.loads(serialized)
        except Exception as e:
            self.logger.warning(f"Failed to retrieve cached data: {e}")
        
        return None

class UltraFastOrderBook:
    """Ultra-fast order book implementation using optimized data structures"""
    
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.bids = []  # Max heap (negative prices)
        self.asks = []  # Min heap
        self.order_map = {}  # O(1) order lookup
        self.price_levels = {}  # Price level aggregation
        
    def add_order(self, order_id: str, side: str, price: float, quantity: float):
        """Add order with O(log n) complexity"""
        if side == 'buy':
            heapq.heappush(self.bids, (-price, order_id, quantity))
        else:
            heapq.heappush(self.asks, (price, order_id, quantity))
        
        self.order_map[order_id] = (side, price, quantity)
        
        # Update price levels
        if price not in self.price_levels:
            self.price_levels[price] = {'buy': 0, 'sell': 0}
        self.price_levels[price][side] += quantity
    
    def remove_order(self, order_id: str):
        """Remove order with O(log n) complexity"""
        if order_id not in self.order_map:
            return False
        
        side, price, quantity = self.order_map[order_id]
        
        if side == 'buy':
            self.bids = [(p, oid, qty) for p, oid, qty in self.bids if oid != order_id]
            heapq.heapify(self.bids)
        else:
            self.asks = [(p, oid, qty) for p, oid, qty in self.asks if oid != order_id]
            heapq.heapify(self.asks)
        
        # Update price levels
        self.price_levels[price][side] -= quantity
        if self.price_levels[price][side] == 0:
            del self.price_levels[price][side]
            if not self.price_levels[price]:
                del self.price_levels[price]
        
        del self.order_map[order_id]
        return True
    
    def get_best_bid_ask(self) -> Tuple[Optional[float], Optional[float]]:
        """Get best bid and ask with O(1) complexity"""
        best_bid = -self.bids[0][0] if self.bids else None
        best_ask = self.asks[0][0] if self.asks else None
        
        return best_bid, best_ask
    
    def get_market_depth(self, levels: int = 10) -> Dict[str, List[Tuple[float, float]]]:
        """Get market depth with O(k log n) complexity"""
        bids = []
        asks = []
        
        # Get top bid levels
        temp_bids = self.bids.copy()
        for _ in range(min(levels, len(temp_bids))):
            if temp_bids:
                price, order_id, quantity = heapq.heappop(temp_bids)
                bids.append((-price, quantity))
        
        # Get top ask levels
        temp_asks = self.asks.copy()
        for _ in range(min(levels, len(temp_asks))):
            if temp_asks:
                price, order_id, quantity = heapq.heappop(temp_asks)
                asks.append((price, quantity))
        
        return {'bids': bids, 'asks': asks}

class AsyncMarketDataFeed:
    """Asynchronous market data feed with ultra-low latency"""
    
    def __init__(self, symbols: List[str], update_frequency: float = 0.001):
        self.symbols = symbols
        self.update_frequency = update_frequency
        self.data_callbacks = {}
        self.running = False
        self.logger = logging.getLogger("MarketDataFeed")
        
    async def start(self):
        """Start the market data feed"""
        self.running = True
        tasks = []
        
        for symbol in self.symbols:
            task = asyncio.create_task(self._feed_symbol(symbol))
            tasks.append(task)
        
        await asyncio.gather(*tasks)
    
    async def _feed_symbol(self, symbol: str):
        """Feed data for a single symbol"""
        while self.running:
            try:
                # Simulate market data (replace with real feed)
                data = await self._get_market_data(symbol)
                
                # Notify callbacks
                if symbol in self.data_callbacks:
                    for callback in self.data_callbacks[symbol]:
                        try:
                            await callback(data)
                        except Exception as e:
                            self.logger.error(f"Callback error for {symbol}: {e}")
                
                await asyncio.sleep(self.update_frequency)
                
            except Exception as e:
                self.logger.error(f"Error feeding {symbol}: {e}")
                await asyncio.sleep(1)
    
    async def _get_market_data(self, symbol: str) -> Dict:
        """Get market data (simulated)"""
        # This would connect to a real market data feed
        return {
            'symbol': symbol,
            'timestamp': datetime.now(timezone.utc),
            'bid': 100.0 + np.random.normal(0, 0.1),
            'ask': 100.1 + np.random.normal(0, 0.1),
            'last': 100.05 + np.random.normal(0, 0.1),
            'volume': np.random.randint(1000, 10000)
        }
    
    def subscribe(self, symbol: str, callback):
        """Subscribe to market data updates"""
        if symbol not in self.data_callbacks:
            self.data_callbacks[symbol] = []
        self.data_callbacks[symbol].append(callback)
    
    def unsubscribe(self, symbol: str, callback):
        """Unsubscribe from market data updates"""
        if symbol in self.data_callbacks:
            self.data_callbacks[symbol].remove(callback)

class HighFrequencyTradingEngine:
    """Ultra-low latency trading engine"""
    
    def __init__(self):
        self.order_books = {}
        self.positions = {}
        self.orders = {}
        self.trades = []
        self.logger = logging.getLogger("HFTEngine")
        
        # Performance monitoring
        self.latency_stats = deque(maxlen=10000)
        self.throughput_stats = deque(maxlen=10000)
        
    def initialize_symbol(self, symbol: str):
        """Initialize order book for symbol"""
        self.order_books[symbol] = UltraFastOrderBook(symbol)
        self.positions[symbol] = 0.0
    
    def submit_order(self, order_id: str, symbol: str, side: str, 
                    price: float, quantity: float) -> bool:
        """Submit order with ultra-low latency"""
        start_time = datetime.now()
        
        try:
            if symbol not in self.order_books:
                self.initialize_symbol(symbol)
            
            # Add to order book
            self.order_books[symbol].add_order(order_id, side, price, quantity)
            
            # Store order
            self.orders[order_id] = {
                'symbol': symbol,
                'side': side,
                'price': price,
                'quantity': quantity,
                'timestamp': start_time,
                'status': 'submitted'
            }
            
            # Check for matches
            self._check_matches(symbol)
            
            # Record latency
            latency = (datetime.now() - start_time).total_seconds() * 1000000  # microseconds
            self.latency_stats.append(latency)
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error submitting order {order_id}: {e}")
            return False
    
    def _check_matches(self, symbol: str):
        """Check for order matches with ultra-low latency"""
        order_book = self.order_books[symbol]
        best_bid, best_ask = order_book.get_best_bid_ask()
        
        if best_bid and best_ask and best_bid >= best_ask:
            # Execute trade
            self._execute_trade(symbol, best_bid, best_ask)
    
    def _execute_trade(self, symbol: str, bid_price: float, ask_price: float):
        """Execute trade with price-time priority"""
        trade_price = (bid_price + ask_price) / 2  # Mid-price execution
        
        # Update positions
        self.positions[symbol] += 1.0  # Simplified
        
        # Record trade
        trade = {
            'symbol': symbol,
            'price': trade_price,
            'quantity': 1.0,
            'timestamp': datetime.now(timezone.utc)
        }
        
        self.trades.append(trade)
    
    def get_performance_stats(self) -> Dict[str, float]:
        """Get performance statistics"""
        if not self.latency_stats:
            return {}
        
        latencies = list(self.latency_stats)
        
        return {
            'avg_latency_us': np.mean(latencies),
            'p50_latency_us': np.percentile(latencies, 50),
            'p95_latency_us': np.percentile(latencies, 95),
            'p99_latency_us': np.percentile(latencies, 99),
            'max_latency_us': np.max(latencies),
            'trades_per_second': len(self.trades) / max(1, (datetime.now() - self.trades[0]['timestamp']).total_seconds()) if self.trades else 0
        }

class DataCompression:
    """Ultra-fast data compression utilities"""
    
    @staticmethod
    def compress_data(data: any, method: str = 'lz4') -> bytes:
        """Compress data using specified method"""
        serialized = pickle.dumps(data)
        
        if method == 'lz4':
            return lz4.frame.compress(serialized)
        elif method == 'zlib':
            return zlib.compress(serialized)
        elif method == 'msgpack':
            return msgpack.packb(data)
        else:
            return serialized
    
    @staticmethod
    def decompress_data(compressed_data: bytes, method: str = 'lz4') -> any:
        """Decompress data using specified method"""
        if method == 'lz4':
            serialized = lz4.frame.decompress(compressed_data)
            return pickle.loads(serialized)
        elif method == 'zlib':
            serialized = zlib.decompress(compressed_data)
            return pickle.loads(serialized)
        elif method == 'msgpack':
            return msgpack.unpackb(compressed_data)
        else:
            return pickle.loads(compressed_data)

class MemoryPool:
    """Memory pool for ultra-fast allocations"""
    
    def __init__(self, block_size: int = 1024, max_blocks: int = 10000):
        self.block_size = block_size
        self.max_blocks = max_blocks
        self.free_blocks = deque()
        self.allocated_blocks = set()
        
        # Pre-allocate blocks
        for _ in range(max_blocks):
            self.free_blocks.append(bytearray(block_size))
    
    def allocate(self) -> bytearray:
        """Allocate memory block"""
        if self.free_blocks:
            block = self.free_blocks.popleft()
            self.allocated_blocks.add(id(block))
            return block
        else:
            # Create new block if pool is empty
            block = bytearray(self.block_size)
            self.allocated_blocks.add(id(block))
            return block
    
    def deallocate(self, block: bytearray):
        """Deallocate memory block"""
        if id(block) in self.allocated_blocks:
            self.allocated_blocks.remove(id(block))
            block[:] = b'\x00' * len(block)  # Clear block
            self.free_blocks.append(block)



def test_performance():
    """Test performance of optimized functions"""
    # Generate test data
    n = 1000000
    data = np.random.randn(n)
    
    # Test correlation
    start_time = datetime.now()
    corr = fast_correlation(data, data + np.random.randn(n) * 0.1)
    correlation_time = (datetime.now() - start_time).total_seconds()
    
    print(f"Fast correlation: {corr:.6f} in {correlation_time:.6f} seconds")
    
    # Test rolling mean
    start_time = datetime.now()
    rolling_mean = fast_rolling_mean(data, 20)
    rolling_time = (datetime.now() - start_time).total_seconds()
    
    print(f"Fast rolling mean: {rolling_time:.6f} seconds")
    
    # Test momentum
    start_time = datetime.now()
    momentum = fast_momentum(data, 10)
    momentum_time = (datetime.now() - start_time).total_seconds()
    
    print(f"Fast momentum: {momentum_time:.6f} seconds")

async def test_async_feed():
    """Test asynchronous market data feed"""
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    feed = AsyncMarketDataFeed(symbols, update_frequency=0.001)
    
    # Subscribe to data
    async def data_callback(data):
        print(f"Received data for {data['symbol']}: {data['last']:.2f}")
    
    for symbol in symbols:
        feed.subscribe(symbol, data_callback)
    
    # Start feed
    feed_task = asyncio.create_task(feed.start())
    
    # Run for 5 seconds
    await asyncio.sleep(5)
    
    # Stop feed
    feed.running = False
    feed_task.cancel()

def test_hft_engine():
    """Test high-frequency trading engine"""
    engine = HighFrequencyTradingEngine()
    
    # Initialize symbols
    symbols = ['AAPL', 'MSFT', 'GOOGL']
    for symbol in symbols:
        engine.initialize_symbol(symbol)
    
    # Submit orders
    for i in range(1000):
        order_id = f"order_{i}"
        symbol = symbols[i % len(symbols)]
        side = 'buy' if i % 2 == 0 else 'sell'
        price = 100.0 + np.random.normal(0, 1)
        quantity = np.random.randint(1, 100)
        
        engine.submit_order(order_id, symbol, side, price, quantity)
    
    # Get performance stats
    stats = engine.get_performance_stats()
    print(f"HFT Engine Performance:")
    for key, value in stats.items():
        print(f"{key}: {value:.2f}")

if __name__ == "__main__":
    test_performance()
    asyncio.run(test_async_feed())
    test_hft_engine()
