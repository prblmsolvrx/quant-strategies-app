# Advanced Caching System for Market Data
# Ultra-fast caching with Redis, memory optimization, and intelligent invalidation

import redis
import pickle
import json
import hashlib
import time
import threading
from typing import Any, Dict, List, Optional, Union, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import aiohttp
import numpy as np
import pandas as pd
from collections import OrderedDict
import logging
from functools import wraps
import weakref
import gc

class CacheStrategy(Enum):
    """Cache strategy enumeration"""
    LRU = "lru"  # Least Recently Used
    LFU = "lfu"  # Least Frequently Used
    TTL = "ttl"  # Time To Live
    WRITE_THROUGH = "write_through"
    WRITE_BACK = "write_back"

@dataclass
class CacheConfig:
    """Cache configuration"""
    max_size: int = 10000
    ttl_seconds: int = 3600
    strategy: CacheStrategy = CacheStrategy.LRU
    enable_compression: bool = True
    enable_serialization: bool = True
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    memory_limit_mb: int = 1024

class AdvancedCache:
    """Advanced caching system with multiple backends"""
    
    def __init__(self, config: CacheConfig):
        self.config = config
        self.logger = logging.getLogger("AdvancedCache")
        
        # Memory cache (L1)
        self.memory_cache = OrderedDict()
        self.access_counts = {}
        self.last_access = {}
        
        # Redis cache (L2)
        try:
            self.redis_client = redis.Redis(
                host=config.redis_host,
                port=config.redis_port,
                db=config.redis_db,
                decode_responses=False
            )
            self.redis_client.ping()
            self.redis_available = True
        except Exception as e:
            self.logger.warning(f"Redis not available: {e}")
            self.redis_client = None
            self.redis_available = False
        
        # Thread safety
        self.lock = threading.RLock()
        
        # Statistics
        self.stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0,
            'memory_usage': 0
        }
        
        # Background cleanup
        self._start_cleanup_thread()
    
    def _start_cleanup_thread(self):
        """Start background cleanup thread"""
        def cleanup_worker():
            while True:
                try:
                    time.sleep(60)  # Cleanup every minute
                    self._cleanup_expired()
                    self._cleanup_memory()
                except Exception as e:
                    self.logger.error(f"Cleanup error: {e}")
        
        cleanup_thread = threading.Thread(target=cleanup_worker, daemon=True)
        cleanup_thread.start()
    
    def _generate_key(self, key: str) -> str:
        """Generate cache key with hash"""
        return hashlib.md5(key.encode()).hexdigest()
    
    def _serialize(self, data: Any) -> bytes:
        """Serialize data for storage"""
        if self.config.enable_serialization:
            return pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL)
        return json.dumps(data).encode()
    
    def _deserialize(self, data: bytes) -> Any:
        """Deserialize data from storage"""
        if self.config.enable_serialization:
            return pickle.loads(data)
        return json.loads(data.decode())
    
    def _compress(self, data: bytes) -> bytes:
        """Compress data if enabled"""
        if self.config.enable_compression:
            import zlib
            return zlib.compress(data)
        return data
    
    def _decompress(self, data: bytes) -> bytes:
        """Decompress data if enabled"""
        if self.config.enable_compression:
            import zlib
            return zlib.decompress(data)
        return data
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        cache_key = self._generate_key(key)
        
        with self.lock:
            # Try memory cache first
            if cache_key in self.memory_cache:
                self.stats['hits'] += 1
                self.access_counts[cache_key] = self.access_counts.get(cache_key, 0) + 1
                self.last_access[cache_key] = time.time()
                
                # Move to end (LRU)
                value = self.memory_cache.pop(cache_key)
                self.memory_cache[cache_key] = value
                
                return value
            
            # Try Redis cache
            if self.redis_available:
                try:
                    redis_data = self.redis_client.get(cache_key)
                    if redis_data:
                        self.stats['hits'] += 1
                        data = self._decompress(redis_data)
                        value = self._deserialize(data)
                        
                        # Store in memory cache
                        self._store_in_memory(cache_key, value)
                        return value
                except Exception as e:
                    self.logger.error(f"Redis get error: {e}")
            
            self.stats['misses'] += 1
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """Set value in cache"""
        cache_key = self._generate_key(key)
        ttl = ttl or self.config.ttl_seconds
        
        with self.lock:
            try:
                # Store in memory cache
                self._store_in_memory(cache_key, value)
                
                # Store in Redis cache
                if self.redis_available:
                    serialized = self._serialize(value)
                    compressed = self._compress(serialized)
                    self.redis_client.setex(cache_key, ttl, compressed)
                
                return True
            except Exception as e:
                self.logger.error(f"Cache set error: {e}")
                return False
    
    def _store_in_memory(self, key: str, value: Any):
        """Store value in memory cache"""
        # Check memory limit
        if len(self.memory_cache) >= self.config.max_size:
            self._evict_oldest()
        
        self.memory_cache[key] = value
        self.access_counts[key] = self.access_counts.get(key, 0) + 1
        self.last_access[key] = time.time()
    
    def _evict_oldest(self):
        """Evict oldest entry based on strategy"""
        if not self.memory_cache:
            return
        
        if self.config.strategy == CacheStrategy.LRU:
            # Remove least recently used
            oldest_key = next(iter(self.memory_cache))
            del self.memory_cache[oldest_key]
        elif self.config.strategy == CacheStrategy.LFU:
            # Remove least frequently used
            oldest_key = min(self.access_counts.keys(), key=lambda k: self.access_counts[k])
            del self.memory_cache[oldest_key]
        
        # Clean up metadata
        if oldest_key in self.access_counts:
            del self.access_counts[oldest_key]
        if oldest_key in self.last_access:
            del self.last_access[oldest_key]
        
        self.stats['evictions'] += 1
    
    def _cleanup_expired(self):
        """Clean up expired entries"""
        current_time = time.time()
        expired_keys = []
        
        for key, last_time in self.last_access.items():
            if current_time - last_time > self.config.ttl_seconds:
                expired_keys.append(key)
        
        for key in expired_keys:
            if key in self.memory_cache:
                del self.memory_cache[key]
            if key in self.access_counts:
                del self.access_counts[key]
            if key in self.last_access:
                del self.last_access[key]
    
    def _cleanup_memory(self):
        """Clean up memory usage"""
        # Force garbage collection
        gc.collect()
        
        # Update memory usage stats
        import sys
        self.stats['memory_usage'] = sys.getsizeof(self.memory_cache)
    
    def delete(self, key: str) -> bool:
        """Delete key from cache"""
        cache_key = self._generate_key(key)
        
        with self.lock:
            # Remove from memory
            if cache_key in self.memory_cache:
                del self.memory_cache[cache_key]
            
            # Remove from Redis
            if self.redis_available:
                try:
                    self.redis_client.delete(cache_key)
                except Exception as e:
                    self.logger.error(f"Redis delete error: {e}")
            
            # Clean up metadata
            if cache_key in self.access_counts:
                del self.access_counts[cache_key]
            if cache_key in self.last_access:
                del self.last_access[cache_key]
            
            return True
    
    def clear(self):
        """Clear all cache"""
        with self.lock:
            self.memory_cache.clear()
            self.access_counts.clear()
            self.last_access.clear()
            
            if self.redis_available:
                try:
                    self.redis_client.flushdb()
                except Exception as e:
                    self.logger.error(f"Redis clear error: {e}")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        total_requests = self.stats['hits'] + self.stats['misses']
        hit_rate = self.stats['hits'] / total_requests if total_requests > 0 else 0
        
        return {
            'hit_rate': hit_rate,
            'hits': self.stats['hits'],
            'misses': self.stats['misses'],
            'evictions': self.stats['evictions'],
            'memory_usage': self.stats['memory_usage'],
            'memory_entries': len(self.memory_cache),
            'redis_available': self.redis_available
        }

def cached(cache: AdvancedCache, ttl: Optional[int] = None):
    """Decorator for caching function results"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key = f"{func.__name__}:{hash(str(args) + str(sorted(kwargs.items())))}"
            
            # Try to get from cache
            result = cache.get(key)
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(key, result, ttl)
            return result
        
        return wrapper
    return decorator

class MarketDataCache:
    """Specialized cache for market data"""
    
    def __init__(self, config: CacheConfig):
        self.cache = AdvancedCache(config)
        self.logger = logging.getLogger("MarketDataCache")
    
    @cached(AdvancedCache(CacheConfig(ttl_seconds=300)))  # 5 minute cache
    def get_historical_data(self, symbol: str, timeframe: str, limit: int) -> pd.DataFrame:
        """Get historical market data with caching"""
        # This would integrate with your data sources
        # For now, return empty DataFrame
        return pd.DataFrame()
    
    @cached(AdvancedCache(CacheConfig(ttl_seconds=60)))  # 1 minute cache
    def get_realtime_price(self, symbol: str) -> float:
        """Get real-time price with caching"""
        # This would integrate with your real-time data feeds
        return 0.0
    
    def invalidate_symbol(self, symbol: str):
        """Invalidate all cache entries for a symbol"""
        # This would clear all cached data for a specific symbol
        pass

# Global cache instance
cache_config = CacheConfig(
    max_size=50000,
    ttl_seconds=3600,
    strategy=CacheStrategy.LRU,
    enable_compression=True,
    memory_limit_mb=2048
)

global_cache = AdvancedCache(cache_config)
market_data_cache = MarketDataCache(cache_config)

def get_cache() -> AdvancedCache:
    """Get global cache instance"""
    return global_cache

def get_market_data_cache() -> MarketDataCache:
    """Get market data cache instance"""
    return market_data_cache

