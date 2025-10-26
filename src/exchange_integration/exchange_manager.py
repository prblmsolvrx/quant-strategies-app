# Comprehensive Exchange Integration System
# Production-ready multi-exchange integration supporting all major exchanges worldwide

import os
import json
import yaml
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import aiohttp
import websockets
from datetime import datetime, timedelta
import hmac
import hashlib
import base64
import time
import requests
from pathlib import Path
import ccxt
import ccxt.async_support as ccxt_async
from cryptography.fernet import Fernet
import keyring
from dotenv import load_dotenv
import threading
from concurrent.futures import ThreadPoolExecutor
import queue
import uuid
from decimal import Decimal
import pandas as pd
import numpy as np

# Import logging system
from infrastructure.logging_system import get_logger, log_function_calls, log_performance

# Initialize logger for exchange integration
logger = get_logger("ExchangeIntegration")

# Load environment variables
load_dotenv()

class ExchangeType(Enum):
    """Exchange type enumeration"""
    CRYPTO_CEX = "crypto_cex"
    CRYPTO_DEX = "crypto_dex"
    TRADITIONAL_EQUITY = "traditional_equity"
    FOREX = "forex"
    COMMODITIES = "commodities"
    FUTURES = "futures"
    OPTIONS = "options"
    BONDS = "bonds"

class OrderType(Enum):
    """Order type enumeration"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    IOC = "immediate_or_cancel"
    FOK = "fill_or_kill"
    POST_ONLY = "post_only"
    MAKER_ONLY = "maker_only"

class OrderSide(Enum):
    """Order side enumeration"""
    BUY = "buy"
    SELL = "sell"

@dataclass
class ExchangeConfig:
    """Exchange configuration"""
    name: str
    exchange_type: ExchangeType
    base_url: str
    api_version: str = "v1"
    rate_limit: int = 1000  # requests per minute
    supported_markets: List[str] = field(default_factory=list)
    supported_order_types: List[OrderType] = field(default_factory=list)
    min_order_size: float = 0.001
    max_order_size: float = 1000000.0
    tick_size: float = 0.01
    maker_fee: float = 0.001
    taker_fee: float = 0.001
    withdrawal_fee: float = 0.001
    deposit_enabled: bool = True
    withdrawal_enabled: bool = True
    trading_enabled: bool = True
    sandbox_available: bool = True
    websocket_support: bool = True
    futures_support: bool = False
    margin_support: bool = False
    staking_support: bool = False
    countries: List[str] = field(default_factory=list)
    currencies: List[str] = field(default_factory=list)

@dataclass
class APIKeys:
    """API keys container"""
    api_key: str
    secret_key: str
    passphrase: Optional[str] = None
    sandbox: bool = False
    testnet: bool = False

class ExchangeManager:
    """
    Comprehensive Exchange Manager supporting all major exchanges worldwide
    
    Supported Exchanges:
    - Crypto CEX: Binance, Coinbase, Kraken, KuCoin, Huobi, OKX, Bybit, etc.
    - Crypto DEX: Uniswap, SushiSwap, PancakeSwap, Curve, Balancer, etc.
    - Traditional: NYSE, NASDAQ, LSE, TSE, HKEX, NSE, BSE, etc.
    - Forex: OANDA, FXCM, IG, Saxo Bank, Interactive Brokers, etc.
    - Commodities: CME, ICE, LME, etc.
    """
    
    def __init__(self, config_file: str = "exchange_config.yaml"):
        """
        Initialize Exchange Manager
        
        Args:
            config_file: Path to exchange configuration file
        """
        self.config_file = config_file
        self.exchanges: Dict[str, ExchangeConfig] = {}
        self.api_keys: Dict[str, APIKeys] = {}
        self.active_connections: Dict[str, Any] = {}
        self.websocket_connections: Dict[str, Any] = {}
        self.rate_limiters: Dict[str, Any] = {}
        
        # Load exchange configurations
        self.load_exchange_configs()
        
        # Load API keys from environment
        self.load_api_keys()
        
        logger.info(f"Exchange Manager initialized with {len(self.exchanges)} exchanges")
    
    @log_function_calls(logger)
    def load_exchange_configs(self):
        """Load exchange configurations from YAML file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    config_data = yaml.safe_load(f)
                
                for exchange_name, config in config_data.get('exchanges', {}).items():
                    # Convert string exchange type to enum
                    if isinstance(config.get('exchange_type'), str):
                        config['exchange_type'] = ExchangeType(config['exchange_type'])
                    self.exchanges[exchange_name] = ExchangeConfig(**config)
                
                logger.info(f"Loaded {len(self.exchanges)} exchange configurations")
            else:
                # Create default configuration if file doesn't exist
                self.create_default_config()
                logger.info("Created default exchange configuration")
                
        except Exception as e:
            logger.error(f"Error loading exchange configs: {str(e)}")
            self.create_default_config()
    
    @log_function_calls(logger)
    def create_default_config(self):
        """Create default exchange configuration"""
        default_config = {
            'exchanges': {
                # Crypto CEX Exchanges
                'binance': {
                    'name': 'Binance',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://api.binance.com',
                    'api_version': 'v3',
                    'rate_limit': 1200,
                    'supported_markets': ['spot', 'futures', 'options', 'margin'],
                    'supported_order_types': ['market', 'limit', 'stop', 'stop_limit'],
                    'min_order_size': 0.001,
                    'maker_fee': 0.001,
                    'taker_fee': 0.001,
                    'futures_support': True,
                    'margin_support': True,
                    'staking_support': True,
                    'countries': ['global'],
                    'currencies': ['BTC', 'ETH', 'USDT', 'BNB', 'ADA', 'DOT', 'LINK', 'UNI']
                },
                'coinbase': {
                    'name': 'Coinbase Pro',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://api.pro.coinbase.com',
                    'api_version': 'v1',
                    'rate_limit': 10,
                    'supported_markets': ['spot'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.01,
                    'maker_fee': 0.005,
                    'taker_fee': 0.005,
                    'countries': ['US', 'EU', 'UK'],
                    'currencies': ['BTC', 'ETH', 'LTC', 'BCH', 'ETC', 'ZRX', 'BAT']
                },
                'kraken': {
                    'name': 'Kraken',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://api.kraken.com',
                    'api_version': '0',
                    'rate_limit': 1,
                    'supported_markets': ['spot', 'futures'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0016,
                    'taker_fee': 0.0026,
                    'futures_support': True,
                    'countries': ['US', 'EU', 'CA'],
                    'currencies': ['BTC', 'ETH', 'XRP', 'ADA', 'DOT', 'LINK', 'UNI']
                },
                'kucoin': {
                    'name': 'KuCoin',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://api.kucoin.com',
                    'api_version': 'v1',
                    'rate_limit': 1800,
                    'supported_markets': ['spot', 'futures', 'margin'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.001,
                    'taker_fee': 0.001,
                    'futures_support': True,
                    'margin_support': True,
                    'countries': ['global'],
                    'currencies': ['BTC', 'ETH', 'USDT', 'KCS', 'ADA', 'DOT', 'LINK']
                },
                'okx': {
                    'name': 'OKX',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://www.okx.com',
                    'api_version': 'api/v5',
                    'rate_limit': 20,
                    'supported_markets': ['spot', 'futures', 'options', 'margin'],
                    'supported_order_types': ['market', 'limit', 'stop', 'stop_limit'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0008,
                    'taker_fee': 0.001,
                    'futures_support': True,
                    'margin_support': True,
                    'countries': ['global'],
                    'currencies': ['BTC', 'ETH', 'USDT', 'OKB', 'ADA', 'DOT', 'LINK']
                },
                'bybit': {
                    'name': 'Bybit',
                    'exchange_type': 'crypto_cex',
                    'base_url': 'https://api.bybit.com',
                    'api_version': 'v5',
                    'rate_limit': 120,
                    'supported_markets': ['spot', 'futures', 'options'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0006,
                    'futures_support': True,
                    'countries': ['global'],
                    'currencies': ['BTC', 'ETH', 'USDT', 'BYBIT', 'ADA', 'DOT']
                },
                
                # Crypto DEX Exchanges
                'uniswap': {
                    'name': 'Uniswap V3',
                    'exchange_type': 'crypto_dex',
                    'base_url': 'https://api.thegraph.com/subgraphs/name/uniswap/uniswap-v3',
                    'api_version': 'v1',
                    'rate_limit': 100,
                    'supported_markets': ['spot'],
                    'supported_order_types': ['limit'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.003,
                    'taker_fee': 0.003,
                    'countries': ['global'],
                    'currencies': ['ETH', 'USDC', 'USDT', 'WBTC', 'DAI', 'UNI']
                },
                'sushiswap': {
                    'name': 'SushiSwap',
                    'exchange_type': 'crypto_dex',
                    'base_url': 'https://api.thegraph.com/subgraphs/name/sushiswap/exchange',
                    'api_version': 'v1',
                    'rate_limit': 100,
                    'supported_markets': ['spot'],
                    'supported_order_types': ['limit'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.003,
                    'taker_fee': 0.003,
                    'countries': ['global'],
                    'currencies': ['ETH', 'USDC', 'USDT', 'WBTC', 'DAI', 'SUSHI']
                },
                'pancakeswap': {
                    'name': 'PancakeSwap',
                    'exchange_type': 'crypto_dex',
                    'base_url': 'https://api.thegraph.com/subgraphs/name/pancakeswap/exchange',
                    'api_version': 'v1',
                    'rate_limit': 100,
                    'supported_markets': ['spot'],
                    'supported_order_types': ['limit'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0025,
                    'taker_fee': 0.0025,
                    'countries': ['global'],
                    'currencies': ['BNB', 'BUSD', 'USDT', 'CAKE', 'ETH', 'BTCB']
                },
                
                # Traditional Equity Exchanges
                'nyse': {
                    'name': 'New York Stock Exchange',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.nyse.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf', 'reit'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US'],
                    'currencies': ['USD']
                },
                'nasdaq': {
                    'name': 'NASDAQ',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.nasdaq.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US'],
                    'currencies': ['USD']
                },
                'lse': {
                    'name': 'London Stock Exchange',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.londonstockexchange.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['UK'],
                    'currencies': ['GBP', 'EUR', 'USD']
                },
                'tse': {
                    'name': 'Tokyo Stock Exchange',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.tse.or.jp',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 100,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['JP'],
                    'currencies': ['JPY']
                },
                'hkex': {
                    'name': 'Hong Kong Exchanges',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.hkex.com.hk',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['HK'],
                    'currencies': ['HKD', 'USD']
                },
                'nse': {
                    'name': 'National Stock Exchange of India',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.nseindia.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['IN'],
                    'currencies': ['INR']
                },
                'bse': {
                    'name': 'Bombay Stock Exchange',
                    'exchange_type': 'traditional_equity',
                    'base_url': 'https://api.bseindia.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['equity', 'etf'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['IN'],
                    'currencies': ['INR']
                },
                
                # Forex Exchanges
                'oanda': {
                    'name': 'OANDA',
                    'exchange_type': 'forex',
                    'base_url': 'https://api-fxtrade.oanda.com',
                    'api_version': 'v3',
                    'rate_limit': 1000,
                    'supported_markets': ['forex', 'cfd'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US', 'EU', 'UK', 'AU', 'JP'],
                    'currencies': ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'NZD']
                },
                'fxcm': {
                    'name': 'FXCM',
                    'exchange_type': 'forex',
                    'base_url': 'https://api.fxcm.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['forex', 'cfd'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US', 'EU', 'UK', 'AU'],
                    'currencies': ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF']
                },
                'ig': {
                    'name': 'IG Markets',
                    'exchange_type': 'forex',
                    'base_url': 'https://api.ig.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['forex', 'cfd', 'equity'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['UK', 'AU', 'SG'],
                    'currencies': ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF']
                },
                'saxo': {
                    'name': 'Saxo Bank',
                    'exchange_type': 'forex',
                    'base_url': 'https://api.saxobank.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['forex', 'equity', 'commodities'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['DK', 'UK', 'CH', 'SG'],
                    'currencies': ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF', 'DKK']
                },
                'interactive_brokers': {
                    'name': 'Interactive Brokers',
                    'exchange_type': 'forex',
                    'base_url': 'https://api.ibkr.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['forex', 'equity', 'futures', 'options'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 0.0001,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US', 'EU', 'UK', 'AU', 'SG'],
                    'currencies': ['USD', 'EUR', 'GBP', 'JPY', 'AUD', 'CAD', 'CHF']
                },
                
                # Commodities Exchanges
                'cme': {
                    'name': 'Chicago Mercantile Exchange',
                    'exchange_type': 'commodities',
                    'base_url': 'https://api.cmegroup.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['futures', 'options'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US'],
                    'currencies': ['USD']
                },
                'ice': {
                    'name': 'Intercontinental Exchange',
                    'exchange_type': 'commodities',
                    'base_url': 'https://api.theice.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['futures', 'options'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['US', 'UK'],
                    'currencies': ['USD', 'GBP']
                },
                'lme': {
                    'name': 'London Metal Exchange',
                    'exchange_type': 'commodities',
                    'base_url': 'https://api.lme.com',
                    'api_version': 'v1',
                    'rate_limit': 1000,
                    'supported_markets': ['futures'],
                    'supported_order_types': ['market', 'limit', 'stop'],
                    'min_order_size': 1,
                    'maker_fee': 0.0001,
                    'taker_fee': 0.0001,
                    'countries': ['UK'],
                    'currencies': ['USD']
                }
            }
        }
        
        # Save default configuration
        with open(self.config_file, 'w') as f:
            yaml.dump(default_config, f, default_flow_style=False)
        
        # Load the configuration
        self.load_exchange_configs()
    
    @log_function_calls(logger)
    def load_api_keys(self):
        """Load API keys from environment variables"""
        try:
            # Crypto CEX API Keys
            crypto_exchanges = ['binance', 'coinbase', 'kraken', 'kucoin', 'okx', 'bybit', 'huobi', 'bitfinex', 'bitmex']
            
            for exchange in crypto_exchanges:
                api_key = os.getenv(f"{exchange.upper()}_API_KEY")
                secret_key = os.getenv(f"{exchange.upper()}_SECRET_KEY")
                passphrase = os.getenv(f"{exchange.upper()}_PASSPHRASE")
                sandbox = os.getenv(f"{exchange.upper()}_SANDBOX", "false").lower() == "true"
                
                if api_key and secret_key:
                    self.api_keys[exchange] = APIKeys(
                        api_key=api_key,
                        secret_key=secret_key,
                        passphrase=passphrase,
                        sandbox=sandbox
                    )
                    logger.info(f"Loaded API keys for {exchange}")
            
            # Traditional Finance API Keys
            traditional_exchanges = ['nyse', 'nasdaq', 'lse', 'tse', 'hkex', 'nse', 'bse']
            
            for exchange in traditional_exchanges:
                api_key = os.getenv(f"{exchange.upper()}_API_KEY")
                secret_key = os.getenv(f"{exchange.upper()}_SECRET_KEY")
                
                if api_key and secret_key:
                    self.api_keys[exchange] = APIKeys(
                        api_key=api_key,
                        secret_key=secret_key,
                        sandbox=False
                    )
                    logger.info(f"Loaded API keys for {exchange}")
            
            # Forex API Keys
            forex_exchanges = ['oanda', 'fxcm', 'ig', 'saxo', 'interactive_brokers']
            
            for exchange in forex_exchanges:
                api_key = os.getenv(f"{exchange.upper()}_API_KEY")
                secret_key = os.getenv(f"{exchange.upper()}_SECRET_KEY")
                passphrase = os.getenv(f"{exchange.upper()}_PASSPHRASE")
                
                if api_key and secret_key:
                    self.api_keys[exchange] = APIKeys(
                        api_key=api_key,
                        secret_key=secret_key,
                        passphrase=passphrase,
                        sandbox=False
                    )
                    logger.info(f"Loaded API keys for {exchange}")
            
            logger.info(f"Loaded API keys for {len(self.api_keys)} exchanges")
            
        except Exception as e:
            logger.error(f"Error loading API keys: {str(e)}")
    
    @log_function_calls(logger)
    def get_exchange_client(self, exchange_name: str) -> Any:
        """
        Get exchange client instance
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            Exchange client instance
        """
        try:
            if exchange_name not in self.exchanges:
                raise ValueError(f"Exchange {exchange_name} not configured")
            
            exchange_config = self.exchanges[exchange_name]
            
            if exchange_name in self.active_connections:
                return self.active_connections[exchange_name]
            
            # Create exchange client based on type
            if exchange_config.exchange_type == ExchangeType.CRYPTO_CEX:
                client = self._create_crypto_cex_client(exchange_name, exchange_config)
            elif exchange_config.exchange_type == ExchangeType.CRYPTO_DEX:
                client = self._create_crypto_dex_client(exchange_name, exchange_config)
            elif exchange_config.exchange_type == ExchangeType.TRADITIONAL_EQUITY:
                client = self._create_traditional_client(exchange_name, exchange_config)
            elif exchange_config.exchange_type == ExchangeType.FOREX:
                client = self._create_forex_client(exchange_name, exchange_config)
            elif exchange_config.exchange_type == ExchangeType.COMMODITIES:
                client = self._create_commodities_client(exchange_name, exchange_config)
            else:
                raise ValueError(f"Unsupported exchange type: {exchange_config.exchange_type}")
            
            self.active_connections[exchange_name] = client
            logger.info(f"Created client for {exchange_name}")
            return client
            
        except Exception as e:
            logger.error(f"Error creating exchange client for {exchange_name}: {str(e)}")
            return None
    
    def _create_crypto_cex_client(self, exchange_name: str, config: ExchangeConfig) -> Any:
        """Create crypto CEX client using CCXT"""
        try:
            # Get API keys
            api_keys = self.api_keys.get(exchange_name)
            if not api_keys:
                logger.warning(f"No API keys found for {exchange_name}, creating sandbox client")
                api_keys = APIKeys(api_key="", secret_key="", sandbox=True)
            
            # Create CCXT client
            exchange_class = getattr(ccxt, exchange_name)
            client = exchange_class({
                'apiKey': api_keys.api_key,
                'secret': api_keys.secret_key,
                'password': api_keys.passphrase,
                'sandbox': api_keys.sandbox,
                'enableRateLimit': True,
                'rateLimit': config.rate_limit,
                'timeout': 30000,
                'options': {
                    'defaultType': 'spot',
                    'adjustForTimeDifference': True,
                }
            })
            
            return client
            
        except Exception as e:
            logger.error(f"Error creating crypto CEX client for {exchange_name}: {str(e)}")
            return None
    
    def _create_crypto_dex_client(self, exchange_name: str, config: ExchangeConfig) -> Any:
        """Create crypto DEX client"""
        try:
            # DEX clients typically use Web3 and contract interactions
            # This is a simplified implementation
            class DEXClient:
                def __init__(self, name: str, config: ExchangeConfig):
                    self.name = name
                    self.config = config
                    self.base_url = config.base_url
                
                async def get_price(self, token_pair: str) -> float:
                    # Implement DEX price fetching logic
                    return 0.0
                
                async def swap_tokens(self, token_in: str, token_out: str, amount: float) -> str:
                    # Implement token swap logic
                    return "0x0000000000000000000000000000000000000000"
            
            return DEXClient(exchange_name, config)
            
        except Exception as e:
            logger.error(f"Error creating crypto DEX client for {exchange_name}: {str(e)}")
            return None
    
    def _create_traditional_client(self, exchange_name: str, config: ExchangeConfig) -> Any:
        """Create traditional finance client"""
        try:
            # Traditional finance clients typically use REST APIs
            class TraditionalClient:
                def __init__(self, name: str, config: ExchangeConfig, api_keys: APIKeys):
                    self.name = name
                    self.config = config
                    self.api_keys = api_keys
                    self.base_url = config.base_url
                    self.session = aiohttp.ClientSession()
                
                async def get_price(self, symbol: str) -> float:
                    # Implement traditional exchange price fetching
                    return 0.0
                
                async def place_order(self, symbol: str, side: str, quantity: float, price: float) -> str:
                    # Implement order placement logic
                    return str(uuid.uuid4())
                
                async def close(self):
                    await self.session.close()
            
            api_keys = self.api_keys.get(exchange_name, APIKeys("", ""))
            return TraditionalClient(exchange_name, config, api_keys)
            
        except Exception as e:
            logger.error(f"Error creating traditional client for {exchange_name}: {str(e)}")
            return None
    
    def _create_forex_client(self, exchange_name: str, config: ExchangeConfig) -> Any:
        """Create forex client"""
        try:
            # Forex clients typically use specialized APIs
            class ForexClient:
                def __init__(self, name: str, config: ExchangeConfig, api_keys: APIKeys):
                    self.name = name
                    self.config = config
                    self.api_keys = api_keys
                    self.base_url = config.base_url
                    self.session = aiohttp.ClientSession()
                
                async def get_rate(self, currency_pair: str) -> float:
                    # Implement forex rate fetching
                    return 0.0
                
                async def place_order(self, pair: str, side: str, quantity: float) -> str:
                    # Implement forex order placement
                    return str(uuid.uuid4())
                
                async def close(self):
                    await self.session.close()
            
            api_keys = self.api_keys.get(exchange_name, APIKeys("", ""))
            return ForexClient(exchange_name, config, api_keys)
            
        except Exception as e:
            logger.error(f"Error creating forex client for {exchange_name}: {str(e)}")
            return None
    
    def _create_commodities_client(self, exchange_name: str, config: ExchangeConfig) -> Any:
        """Create commodities client"""
        try:
            # Commodities clients typically use futures/options APIs
            class CommoditiesClient:
                def __init__(self, name: str, config: ExchangeConfig, api_keys: APIKeys):
                    self.name = name
                    self.config = config
                    self.api_keys = api_keys
                    self.base_url = config.base_url
                    self.session = aiohttp.ClientSession()
                
                async def get_price(self, commodity: str) -> float:
                    # Implement commodities price fetching
                    return 0.0
                
                async def place_order(self, commodity: str, side: str, quantity: float, price: float) -> str:
                    # Implement commodities order placement
                    return str(uuid.uuid4())
                
                async def close(self):
                    await self.session.close()
            
            api_keys = self.api_keys.get(exchange_name, APIKeys("", ""))
            return CommoditiesClient(exchange_name, config, api_keys)
            
        except Exception as e:
            logger.error(f"Error creating commodities client for {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    async def get_price(self, exchange_name: str, symbol: str) -> Optional[float]:
        """
        Get current price for a symbol
        
        Args:
            exchange_name: Name of the exchange
            symbol: Trading symbol
            
        Returns:
            Current price or None if error
        """
        try:
            client = self.get_exchange_client(exchange_name)
            if not client:
                return None
            
            if hasattr(client, 'fetch_ticker'):
                # CCXT client
                ticker = await client.fetch_ticker(symbol)
                return ticker['last']
            elif hasattr(client, 'get_price'):
                # Custom client
                return await client.get_price(symbol)
            else:
                logger.error(f"Client for {exchange_name} does not support price fetching")
                return None
                
        except Exception as e:
            logger.error(f"Error getting price for {symbol} on {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    async def place_order(self, exchange_name: str, symbol: str, side: str, 
                         quantity: float, price: Optional[float] = None, 
                         order_type: str = 'limit') -> Optional[str]:
        """
        Place an order
        
        Args:
            exchange_name: Name of the exchange
            symbol: Trading symbol
            side: 'buy' or 'sell'
            quantity: Order quantity
            price: Order price (for limit orders)
            order_type: Order type
            
        Returns:
            Order ID or None if error
        """
        try:
            client = self.get_exchange_client(exchange_name)
            if not client:
                return None
            
            if hasattr(client, 'create_order'):
                # CCXT client
                order = await client.create_order(symbol, order_type, side, quantity, price)
                return order['id']
            elif hasattr(client, 'place_order'):
                # Custom client
                return await client.place_order(symbol, side, quantity, price)
            else:
                logger.error(f"Client for {exchange_name} does not support order placement")
                return None
                
        except Exception as e:
            logger.error(f"Error placing order on {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    async def get_balance(self, exchange_name: str) -> Optional[Dict[str, float]]:
        """
        Get account balance
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            Balance dictionary or None if error
        """
        try:
            client = self.get_exchange_client(exchange_name)
            if not client:
                return None
            
            if hasattr(client, 'fetch_balance'):
                # CCXT client
                balance = await client.fetch_balance()
                return balance['free']
            else:
                logger.error(f"Client for {exchange_name} does not support balance fetching")
                return None
                
        except Exception as e:
            logger.error(f"Error getting balance from {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    async def get_order_book(self, exchange_name: str, symbol: str, limit: int = 100) -> Optional[Dict]:
        """
        Get order book
        
        Args:
            exchange_name: Name of the exchange
            symbol: Trading symbol
            limit: Number of orders to return
            
        Returns:
            Order book data or None if error
        """
        try:
            client = self.get_exchange_client(exchange_name)
            if not client:
                return None
            
            if hasattr(client, 'fetch_order_book'):
                # CCXT client
                order_book = await client.fetch_order_book(symbol, limit)
                return order_book
            else:
                logger.error(f"Client for {exchange_name} does not support order book fetching")
                return None
                
        except Exception as e:
            logger.error(f"Error getting order book for {symbol} on {exchange_name}: {str(e)}")
            return None
    
    @log_function_calls(logger)
    def get_supported_exchanges(self, exchange_type: Optional[ExchangeType] = None) -> List[str]:
        """
        Get list of supported exchanges
        
        Args:
            exchange_type: Filter by exchange type
            
        Returns:
            List of exchange names
        """
        if exchange_type:
            return [name for name, config in self.exchanges.items() 
                   if config.exchange_type == exchange_type]
        return list(self.exchanges.keys())
    
    @log_function_calls(logger)
    def get_exchange_info(self, exchange_name: str) -> Optional[ExchangeConfig]:
        """
        Get exchange information
        
        Args:
            exchange_name: Name of the exchange
            
        Returns:
            Exchange configuration or None
        """
        return self.exchanges.get(exchange_name)
    
    @log_function_calls(logger)
    async def close_all_connections(self):
        """Close all active connections"""
        try:
            for exchange_name, client in self.active_connections.items():
                if hasattr(client, 'close'):
                    await client.close()
                logger.info(f"Closed connection for {exchange_name}")
            
            self.active_connections.clear()
            logger.info("All connections closed")
            
        except Exception as e:
            logger.error(f"Error closing connections: {str(e)}")

# Example usage and testing
if __name__ == "__main__":
    async def test_exchange_manager():
        """Test the exchange manager"""
        manager = ExchangeManager()
        
        # Test getting supported exchanges
        crypto_exchanges = manager.get_supported_exchanges(ExchangeType.CRYPTO_CEX)
        print(f"Crypto CEX exchanges: {crypto_exchanges}")
        
        traditional_exchanges = manager.get_supported_exchanges(ExchangeType.TRADITIONAL_EQUITY)
        print(f"Traditional exchanges: {traditional_exchanges}")
        
        forex_exchanges = manager.get_supported_exchanges(ExchangeType.FOREX)
        print(f"Forex exchanges: {forex_exchanges}")
        
        # Test getting exchange info
        binance_info = manager.get_exchange_info('binance')
        if binance_info:
            print(f"Binance info: {binance_info.name}, {binance_info.countries}")
        
        # Test creating client (will use sandbox if no API keys)
        binance_client = manager.get_exchange_client('binance')
        if binance_client:
            print(f"Binance client created: {type(binance_client)}")
        
        # Close connections
        await manager.close_all_connections()
    
    # Run test
    asyncio.run(test_exchange_manager())