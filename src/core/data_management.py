import asyncio
import aiohttp
import pandas as pd
import numpy as np
from datetime import datetime, timezone, timedelta
import logging
from typing import List, Dict, Optional, Any, Union, Tuple
import yfinance as yf
import ccxt
import requests
from dataclasses import dataclass
import json
import sqlite3
import psycopg2
from sqlalchemy import create_engine, text
import redis
import h5py
import zarr
import dask.dataframe as dd
from dask.distributed import Client
import s3fs
import boto3
from concurrent.futures import ThreadPoolExecutor, as_completed
import time
import hashlib
import gzip
import lz4.frame
from pathlib import Path
import schedule
import threading

@dataclass
class DataSource:
    """Data source configuration"""
    name: str
    source_type: str  # 'api', 'database', 'file', 'stream'
    endpoint: str
    api_key: Optional[str] = None
    rate_limit: int = 1000  # requests per minute
    timeout: int = 30
    retry_attempts: int = 3
    priority: int = 1  # 1 = highest priority

@dataclass
class MarketData:
    """Standardized market data structure"""
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str
    data_quality: float = 1.0  # 0-1 quality score

class DataQualityChecker:
    """Advanced data quality assessment"""
    
    def __init__(self):
        self.quality_rules = {
            'price_validation': self._validate_prices,
            'volume_validation': self._validate_volume,
            'timestamp_validation': self._validate_timestamp,
            'outlier_detection': self._detect_outliers,
            'missing_data_detection': self._detect_missing_data,
            'consistency_check': self._check_consistency
        }
    
    def assess_quality(self, data: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive data quality assessment"""
        quality_report = {
            'overall_score': 0.0,
            'issues': [],
            'recommendations': [],
            'detailed_scores': {}
        }
        
        total_score = 0.0
        rule_count = 0
        
        for rule_name, rule_func in self.quality_rules.items():
            try:
                score, issues, recommendations = rule_func(data)
                quality_report['detailed_scores'][rule_name] = score
                quality_report['issues'].extend(issues)
                quality_report['recommendations'].extend(recommendations)
                
                total_score += score
                rule_count += 1
                
            except Exception as e:
                logging.error(f"Error in quality rule {rule_name}: {e}")
                quality_report['issues'].append(f"Quality rule {rule_name} failed: {e}")
        
        quality_report['overall_score'] = total_score / rule_count if rule_count > 0 else 0.0
        
        return quality_report
    
    def _validate_prices(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Validate price data"""
        issues = []
        recommendations = []
        score = 1.0
        
        # Check for negative prices
        price_columns = ['open', 'high', 'low', 'close']
        for col in price_columns:
            if col in data.columns:
                negative_prices = (data[col] <= 0).sum()
                if negative_prices > 0:
                    issues.append(f"Found {negative_prices} negative/zero prices in {col}")
                    score -= 0.2
        
        # Check OHLC consistency
        if all(col in data.columns for col in price_columns):
            invalid_ohlc = (
                (data['high'] < data['low']) |
                (data['high'] < data['open']) |
                (data['high'] < data['close']) |
                (data['low'] > data['open']) |
                (data['low'] > data['close'])
            ).sum()
            
            if invalid_ohlc > 0:
                issues.append(f"Found {invalid_ohlc} invalid OHLC combinations")
                score -= 0.3
                recommendations.append("Review OHLC data for consistency")
        
        # Check for extreme price movements
        if 'close' in data.columns and len(data) > 1:
            returns = data['close'].pct_change().abs()
            extreme_moves = (returns > 0.5).sum()  # 50% moves
            if extreme_moves > 0:
                issues.append(f"Found {extreme_moves} extreme price movements (>50%)")
                score -= 0.1
        
        return max(0.0, score), issues, recommendations
    
    def _validate_volume(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Validate volume data"""
        issues = []
        recommendations = []
        score = 1.0
        
        if 'volume' in data.columns:
            # Check for negative volume
            negative_volume = (data['volume'] < 0).sum()
            if negative_volume > 0:
                issues.append(f"Found {negative_volume} negative volume values")
                score -= 0.3
            
            # Check for zero volume
            zero_volume = (data['volume'] == 0).sum()
            if zero_volume > len(data) * 0.1:  # More than 10% zero volume
                issues.append(f"Found {zero_volume} zero volume values ({zero_volume/len(data)*100:.1f}%)")
                score -= 0.2
                recommendations.append("Consider filtering out zero volume periods")
        
        return max(0.0, score), issues, recommendations
    
    def _validate_timestamp(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Validate timestamp data"""
        issues = []
        recommendations = []
        score = 1.0
        
        if 'timestamp' in data.columns:
            # Check for duplicate timestamps
            duplicates = data['timestamp'].duplicated().sum()
            if duplicates > 0:
                issues.append(f"Found {duplicates} duplicate timestamps")
                score -= 0.3
                recommendations.append("Remove duplicate timestamps")
            
            # Check for future timestamps
            now = datetime.now(timezone.utc)
            future_timestamps = (data['timestamp'] > now).sum()
            if future_timestamps > 0:
                issues.append(f"Found {future_timestamps} future timestamps")
                score -= 0.2
            
            # Check for gaps in time series
            if len(data) > 1:
                time_diffs = data['timestamp'].diff().dropna()
                expected_interval = time_diffs.mode().iloc[0] if len(time_diffs) > 0 else None
                
                if expected_interval:
                    large_gaps = (time_diffs > expected_interval * 2).sum()
                    if large_gaps > 0:
                        issues.append(f"Found {large_gaps} large time gaps")
                        score -= 0.1
        
        return max(0.0, score), issues, recommendations
    
    def _detect_outliers(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Detect outliers in price data"""
        issues = []
        recommendations = []
        score = 1.0
        
        if 'close' in data.columns and len(data) > 20:
            # Use IQR method for outlier detection
            Q1 = data['close'].quantile(0.25)
            Q3 = data['close'].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = ((data['close'] < lower_bound) | (data['close'] > upper_bound)).sum()
            outlier_rate = outliers / len(data)
            
            if outlier_rate > 0.05:  # More than 5% outliers
                issues.append(f"Found {outliers} outliers ({outlier_rate*100:.1f}%)")
                score -= outlier_rate * 2
                recommendations.append("Review outliers for data quality issues")
        
        return max(0.0, score), issues, recommendations
    
    def _detect_missing_data(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Detect missing data"""
        issues = []
        recommendations = []
        score = 1.0
        
        missing_data = data.isnull().sum()
        total_cells = len(data) * len(data.columns)
        missing_rate = missing_data.sum() / total_cells
        
        if missing_rate > 0.01:  # More than 1% missing data
            issues.append(f"Found {missing_data.sum()} missing values ({missing_rate*100:.1f}%)")
            score -= missing_rate * 5
            
            for col, missing_count in missing_data.items():
                if missing_count > 0:
                    col_missing_rate = missing_count / len(data)
                    if col_missing_rate > 0.05:  # More than 5% missing in a column
                        recommendations.append(f"Consider imputation for {col} ({col_missing_rate*100:.1f}% missing)")
        
        return max(0.0, score), issues, recommendations
    
    def _check_consistency(self, data: pd.DataFrame) -> Tuple[float, List[str], List[str]]:
        """Check data consistency across sources"""
        issues = []
        recommendations = []
        score = 1.0
        
        # Check for data source consistency if multiple sources
        if 'source' in data.columns:
            sources = data['source'].unique()
            if len(sources) > 1:
                # Check for conflicting data from different sources
                for symbol in data['symbol'].unique() if 'symbol' in data.columns else [None]:
                    symbol_data = data[data['symbol'] == symbol] if symbol else data
                    
                    for source in sources:
                        source_data = symbol_data[symbol_data['source'] == source]
                        if len(source_data) > 0:
                            # Compare with other sources
                            other_sources = [s for s in sources if s != source]
                            for other_source in other_sources:
                                other_data = symbol_data[symbol_data['source'] == other_source]
                                if len(other_data) > 0:
                                    # Check for significant differences
                                    if 'close' in source_data.columns and 'close' in other_data.columns:
                                        source_mean = source_data['close'].mean()
                                        other_mean = other_data['close'].mean()
                                        if abs(source_mean - other_mean) / other_mean > 0.1:  # 10% difference
                                            issues.append(f"Significant price difference between {source} and {other_source}")
                                            score -= 0.2
        
        return max(0.0, score), issues, recommendations

class DataPreprocessor:
    """Advanced data preprocessing pipeline"""
    
    def __init__(self):
        self.quality_checker = DataQualityChecker()
        self.logger = logging.getLogger("DataPreprocessor")
    
    def preprocess_data(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Comprehensive data preprocessing"""
        processed_data = data.copy()
        
        # Data quality assessment
        quality_report = self.quality_checker.assess_quality(processed_data)
        self.logger.info(f"Data quality score: {quality_report['overall_score']:.2f}")
        
        # Handle missing data
        if config.get('handle_missing_data', True):
            processed_data = self._handle_missing_data(processed_data, config)
        
        # Remove outliers
        if config.get('remove_outliers', False):
            processed_data = self._remove_outliers(processed_data, config)
        
        # Data normalization
        if config.get('normalize_data', False):
            processed_data = self._normalize_data(processed_data, config)
        
        # Feature engineering
        if config.get('feature_engineering', True):
            processed_data = self._engineer_features(processed_data, config)
        
        # Data validation
        processed_data = self._validate_processed_data(processed_data, config)
        
        return processed_data
    
    def _handle_missing_data(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Handle missing data"""
        method = config.get('missing_data_method', 'forward_fill')
        
        if method == 'forward_fill':
            data = data.fillna(method='ffill')
        elif method == 'backward_fill':
            data = data.fillna(method='bfill')
        elif method == 'interpolate':
            data = data.interpolate()
        elif method == 'drop':
            data = data.dropna()
        elif method == 'mean':
            numeric_columns = data.select_dtypes(include=[np.number]).columns
            data[numeric_columns] = data[numeric_columns].fillna(data[numeric_columns].mean())
        
        return data
    
    def _remove_outliers(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Remove outliers"""
        method = config.get('outlier_method', 'iqr')
        threshold = config.get('outlier_threshold', 1.5)
        
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        
        for col in numeric_columns:
            if method == 'iqr':
                Q1 = data[col].quantile(0.25)
                Q3 = data[col].quantile(0.75)
                IQR = Q3 - Q1
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                data = data[(data[col] >= lower_bound) & (data[col] <= upper_bound)]
            
            elif method == 'zscore':
                z_scores = np.abs((data[col] - data[col].mean()) / data[col].std())
                data = data[z_scores < threshold]
        
        return data
    
    def _normalize_data(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Normalize data"""
        method = config.get('normalization_method', 'minmax')
        columns = config.get('normalize_columns', data.select_dtypes(include=[np.number]).columns)
        
        for col in columns:
            if method == 'minmax':
                data[col] = (data[col] - data[col].min()) / (data[col].max() - data[col].min())
            elif method == 'zscore':
                data[col] = (data[col] - data[col].mean()) / data[col].std()
            elif method == 'robust':
                median = data[col].median()
                mad = np.median(np.abs(data[col] - median))
                data[col] = (data[col] - median) / mad
        
        return data
    
    def _engineer_features(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Engineer features"""
        if 'close' in data.columns:
            # Price-based features
            data['returns'] = data['close'].pct_change()
            data['log_returns'] = np.log(data['close'] / data['close'].shift(1))
            data['volatility'] = data['returns'].rolling(window=20).std()
            data['sma_20'] = data['close'].rolling(window=20).mean()
            data['sma_50'] = data['close'].rolling(window=50).mean()
            data['rsi'] = self._calculate_rsi(data['close'], 14)
            data['bollinger_upper'] = data['sma_20'] + 2 * data['volatility']
            data['bollinger_lower'] = data['sma_20'] - 2 * data['volatility']
            
            # Volume-based features
            if 'volume' in data.columns:
                data['volume_sma'] = data['volume'].rolling(window=20).mean()
                data['volume_ratio'] = data['volume'] / data['volume_sma']
                data['price_volume'] = data['close'] * data['volume']
        
        return data
    
    def _calculate_rsi(self, prices: pd.Series, window: int = 14) -> pd.Series:
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=window).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=window).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    def _validate_processed_data(self, data: pd.DataFrame, config: Dict[str, Any]) -> pd.DataFrame:
        """Validate processed data"""
        # Check for infinite values
        infinite_mask = np.isinf(data.select_dtypes(include=[np.number])).any(axis=1)
        if infinite_mask.any():
            self.logger.warning(f"Found {infinite_mask.sum()} rows with infinite values")
            data = data[~infinite_mask]
        
        # Check for NaN values
        nan_mask = data.isnull().any(axis=1)
        if nan_mask.any():
            self.logger.warning(f"Found {nan_mask.sum()} rows with NaN values")
            data = data.dropna()
        
        return data

class MultiSourceDataManager:
    """Multi-source data management system"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.data_sources = {}
        self.data_cache = {}
        self.quality_checker = DataQualityChecker()
        self.preprocessor = DataPreprocessor()
        self.logger = logging.getLogger("DataManager")
        
        # Initialize data sources
        self._initialize_sources()
        
        # Initialize storage
        self._initialize_storage()
    
    def _initialize_sources(self):
        """Initialize data sources"""
        for source_config in self.config.get('sources', []):
            source = DataSource(source_config)
            self.data_sources[source.name] = source
    
    def _initialize_storage(self):
        """Initialize storage systems"""
        # Initialize database connections
        self.db_connections = {}
        for db_config in self.config.get('databases', []):
            if db_config['type'] == 'postgresql':
                self.db_connections[db_config['name']] = create_engine(db_config['connection_string'])
            elif db_config['type'] == 'sqlite':
                self.db_connections[db_config['name']] = create_engine(f"sqlite:///{db_config['path']}")
        
        # Initialize Redis for caching
        self.redis_client = redis.Redis(
            host=self.config.get('redis', {}).get('host', 'localhost'),
            port=self.config.get('redis', {}).get('port', 6379),
            db=self.config.get('redis', {}).get('db', 0)
        )
        
        # Initialize S3 for large data storage
        if 's3' in self.config:
            self.s3_client = boto3.client('s3', self.config['s3'])
        else:
            self.s3_client = None
    
    async def fetch_data(self, symbol: str, start_date: datetime, 
                        end_date: datetime, source: str = None) -> List[MarketData]:
        """Fetch data from multiple sources"""
        if source:
            sources = [source]
        else:
            sources = list(self.data_sources.keys())
        
        all_data = []
        
        for source_name in sources:
            try:
                data = await self._fetch_from_source(symbol, start_date, end_date, source_name)
                all_data.extend(data)
            except Exception as e:
                self.logger.error(f"Error fetching data from {source_name}: {e}")
        
        # Merge and deduplicate data
        merged_data = self._merge_data(all_data)
        
        # Quality check
        quality_report = self.quality_checker.assess_quality(merged_data)
        self.logger.info(f"Data quality for {symbol}: {quality_report['overall_score']:.2f}")
        
        return merged_data
    
    async def _fetch_from_source(self, symbol: str, start_date: datetime, 
                               end_date: datetime, source_name: str) -> List[MarketData]:
        """Fetch data from a specific source"""
        source = self.data_sources[source_name]
        
        # Check cache first
        cache_key = f"{source_name}:{symbol}:{start_date}:{end_date}"
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            return cached_data
        
        # Fetch from source
        if source.source_type == 'api':
            data = await self._fetch_from_api(symbol, start_date, end_date, source)
        elif source.source_type == 'database':
            data = await self._fetch_from_database(symbol, start_date, end_date, source)
        elif source.source_type == 'file':
            data = await self._fetch_from_file(symbol, start_date, end_date, source)
        else:
            raise ValueError(f"Unknown source type: {source.source_type}")
        
        # Cache the data
        self._cache_data(cache_key, data)
        
        return data
    
    async def _fetch_from_api(self, symbol: str, start_date: datetime, 
                            end_date: datetime, source: DataSource) -> List[MarketData]:
        """Fetch data from API"""
        if source.name == 'yahoo':
            return await self._fetch_yahoo_data(symbol, start_date, end_date)
        elif source.name == 'binance':
            return await self._fetch_binance_data(symbol, start_date, end_date)
        elif source.name == 'alpha_vantage':
            return await self._fetch_alpha_vantage_data(symbol, start_date, end_date)
        else:
            raise ValueError(f"Unknown API source: {source.name}")
    
    async def _fetch_yahoo_data(self, symbol: str, start_date: datetime, 
                              end_date: datetime) -> List[MarketData]:
        """Fetch data from Yahoo Finance"""
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(start=start_date, end=end_date)
            
            market_data = []
            for timestamp, row in data.iterrows():
                market_data.append(MarketData(
                    symbol=symbol,
                    timestamp=timestamp,
                    open=row['Open'],
                    high=row['High'],
                    low=row['Low'],
                    close=row['Close'],
                    volume=row['Volume'],
                    source='yahoo'
                ))
            
            return market_data
            
        except Exception as e:
            self.logger.error(f"Error fetching Yahoo data for {symbol}: {e}")
            return []
    
    async def _fetch_binance_data(self, symbol: str, start_date: datetime, 
                                end_date: datetime) -> List[MarketData]:
        """Fetch data from Binance"""
        try:
            exchange = ccxt.binance()
            
            # Convert datetime to milliseconds
            start_ms = int(start_date.timestamp() * 1000)
            end_ms = int(end_date.timestamp() * 1000)
            
            # Fetch OHLCV data
            ohlcv = exchange.fetch_ohlcv(symbol, '1d', start_ms, limit=1000)
            
            market_data = []
            for candle in ohlcv:
                timestamp = datetime.fromtimestamp(candle[0] / 1000, tz=timezone.utc)
                market_data.append(MarketData(
                    symbol=symbol,
                    timestamp=timestamp,
                    open=candle[1],
                    high=candle[2],
                    low=candle[3],
                    close=candle[4],
                    volume=candle[5],
                    source='binance'
                ))
            
            return market_data
            
        except Exception as e:
            self.logger.error(f"Error fetching Binance data for {symbol}: {e}")
            return []
    
    async def _fetch_alpha_vantage_data(self, symbol: str, start_date: datetime, 
                                      end_date: datetime) -> List[MarketData]:
        """Fetch data from Alpha Vantage"""
        try:
            api_key = self.data_sources['alpha_vantage'].api_key
            url = f"https://www.alphavantage.co/query"
            
            params = {
                'function': 'TIME_SERIES_DAILY',
                'symbol': symbol,
                'apikey': api_key,
                'outputsize': 'full'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    data = await response.json()
            
            if 'Time Series (Daily)' not in data:
                self.logger.error(f"Invalid response from Alpha Vantage: {data}")
                return []
            
            market_data = []
            for date_str, values in data['Time Series (Daily)'].items():
                timestamp = datetime.strptime(date_str, '%Y-%m-%d').replace(tzinfo=timezone.utc)
                
                if start_date <= timestamp <= end_date:
                    market_data.append(MarketData(
                        symbol=symbol,
                        timestamp=timestamp,
                        open=float(values['1. open']),
                        high=float(values['2. high']),
                        low=float(values['3. low']),
                        close=float(values['4. close']),
                        volume=float(values['5. volume']),
                        source='alpha_vantage'
                    ))
            
            return market_data
            
        except Exception as e:
            self.logger.error(f"Error fetching Alpha Vantage data for {symbol}: {e}")
            return []
    
    async def _fetch_from_database(self, symbol: str, start_date: datetime, 
                                 end_date: datetime, source: DataSource) -> List[MarketData]:
        """Fetch data from database"""
        # Implementation depends on database type
        # This is a placeholder for database fetching
        return []
    
    async def _fetch_from_file(self, symbol: str, start_date: datetime, 
                             end_date: datetime, source: DataSource) -> List[MarketData]:
        """Fetch data from file"""
        # Implementation depends on file format
        # This is a placeholder for file fetching
        return []
    
    def _merge_data(self, data_list: List[MarketData]) -> pd.DataFrame:
        """Merge data from multiple sources"""
        if not data_list:
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'symbol': d.symbol,
            'timestamp': d.timestamp,
            'open': d.open,
            'high': d.high,
            'low': d.low,
            'close': d.close,
            'volume': d.volume,
            'source': d.source,
            'data_quality': d.data_quality
        } for d in data_list])
        
        # Sort by timestamp
        df = df.sort_values('timestamp')
        
        # Remove duplicates (keep highest quality)
        df = df.sort_values('data_quality', ascending=False).drop_duplicates(
            subset=['symbol', 'timestamp'], keep='first'
        )
        
        return df
    
    def _get_from_cache(self, key: str) -> Optional[List[MarketData]]:
        """Get data from cache"""
        try:
            cached_data = self.redis_client.get(key)
            if cached_data:
                return pickle.loads(cached_data)
        except Exception as e:
            self.logger.warning(f"Error retrieving from cache: {e}")
        
        return None
    
    def _cache_data(self, key: str, data: List[MarketData]):
        """Cache data"""
        try:
            # Compress data before caching
            compressed_data = lz4.frame.compress(pickle.dumps(data))
            self.redis_client.setex(key, 3600, compressed_data)  # Cache for 1 hour
        except Exception as e:
            self.logger.warning(f"Error caching data: {e}")
    
    def store_data(self, data: pd.DataFrame, storage_config: Dict[str, Any]):
        """Store processed data"""
        storage_type = storage_config.get('type', 'database')
        
        if storage_type == 'database':
            self._store_in_database(data, storage_config)
        elif storage_type == 's3':
            self._store_in_s3(data, storage_config)
        elif storage_type == 'file':
            self._store_in_file(data, storage_config)
        else:
            raise ValueError(f"Unknown storage type: {storage_type}")
    
    def _store_in_database(self, data: pd.DataFrame, config: Dict[str, Any]):
        """Store data in database"""
        db_name = config.get('database', 'default')
        table_name = config.get('table', 'market_data')
        
        if db_name in self.db_connections:
            engine = self.db_connections[db_name]
            data.to_sql(table_name, engine, if_exists='append', index=False)
        else:
            raise ValueError(f"Database {db_name} not found")
    
    def _store_in_s3(self, data: pd.DataFrame, config: Dict[str, Any]):
        """Store data in S3"""
        if not self.s3_client:
            raise ValueError("S3 client not initialized")
        
        bucket = config.get('bucket')
        key = config.get('key')
        
        # Convert to Parquet for efficient storage
        parquet_data = data.to_parquet()
        
        self.s3_client.put_object(
            Bucket=bucket,
            Key=key,
            Body=parquet_data
        )
    
    def _store_in_file(self, data: pd.DataFrame, config: Dict[str, Any]):
        """Store data in file"""
        file_path = config.get('path')
        file_format = config.get('format', 'csv')
        
        if file_format == 'csv':
            data.to_csv(file_path, index=False)
        elif file_format == 'parquet':
            data.to_parquet(file_path, index=False)
        elif file_format == 'hdf5':
            data.to_hdf(file_path, key='data', mode='w')
        else:
            raise ValueError(f"Unknown file format: {file_format}")



async def test_data_manager():
    """Test the data management system"""
    config = {
        'sources': [
            {
                'name': 'yahoo',
                'source_type': 'api',
                'endpoint': 'https://finance.yahoo.com',
                'rate_limit': 2000,
                'priority': 1
            },
            {
                'name': 'binance',
                'source_type': 'api',
                'endpoint': 'https://api.binance.com',
                'rate_limit': 1200,
                'priority': 2
            }
        ],
        'databases': [
            {
                'name': 'default',
                'type': 'sqlite',
                'path': 'market_data.db'
            }
        ],
        'redis': {
            'host': 'localhost',
            'port': 6379,
            'db': 0
        }
    }
    
    # Initialize data manager
    data_manager = MultiSourceDataManager(config)
    
    # Fetch data
    start_date = datetime.now(timezone.utc) - timedelta(days=30)
    end_date = datetime.now(timezone.utc)
    
    data = await data_manager.fetch_data('AAPL', start_date, end_date)
    
    print(f"Fetched {len(data)} data points")
    
    # Preprocess data
    preprocessor = DataPreprocessor()
    processed_data = preprocessor.preprocess_data(data, {
        'handle_missing_data': True,
        'remove_outliers': False,
        'normalize_data': False,
        'feature_engineering': True
    })
    
    print(f"Processed data shape: {processed_data.shape}")
    print(f"Columns: {list(processed_data.columns)}")

if __name__ == "__main__":
    asyncio.run(test_data_manager())
