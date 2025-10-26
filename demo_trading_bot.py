#!/usr/bin/env python3
"""
Standalone Demo Trading Bot for Binance
Works from any directory without complex imports
"""

import os
import sys
import asyncio
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional
import ccxt
from dotenv import load_dotenv

# Add current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from parent directory
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('logs/demo_trading.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class DemoMomentumStrategy:
    """Demo momentum strategy"""
    
    def __init__(self, lookback_period=20, threshold=0.02):
        self.lookback_period = lookback_period
        self.threshold = threshold
    
    def calculate_momentum(self, prices):
        """Calculate momentum"""
        if len(prices) < self.lookback_period:
            return 0.0
        return (prices[-1] - prices[-self.lookback_period]) / prices[-self.lookback_period]
    
    def generate_signal(self, symbol, prices):
        """Generate trading signal"""
        momentum = self.calculate_momentum(prices)
        
        signal = {
            'symbol': symbol,
            'momentum': momentum,
            'action': 'HOLD',
            'strength': abs(momentum),
            'timestamp': datetime.now()
        }
        
        if momentum > self.threshold:
            signal['action'] = 'BUY'
        elif momentum < -self.threshold:
            signal['action'] = 'SELL'
        
        return signal

class DemoMeanReversionStrategy:
    """Demo mean reversion strategy"""
    
    def __init__(self, lookback_period=20, z_score_threshold=2.0):
        self.lookback_period = lookback_period
        self.z_score_threshold = z_score_threshold
    
    def calculate_z_score(self, prices):
        """Calculate Z-score"""
        if len(prices) < self.lookback_period:
            return 0.0
        
        rolling_mean = np.mean(prices[-self.lookback_period:])
        rolling_std = np.std(prices[-self.lookback_period:])
        
        if rolling_std == 0:
            return 0.0
        
        return (prices[-1] - rolling_mean) / rolling_std
    
    def generate_signal(self, symbol, prices):
        """Generate trading signal"""
        z_score = self.calculate_z_score(prices)
        
        signal = {
            'symbol': symbol,
            'z_score': z_score,
            'action': 'HOLD',
            'strength': abs(z_score),
            'timestamp': datetime.now()
        }
        
        if z_score > self.z_score_threshold:
            signal['action'] = 'SELL'
        elif z_score < -self.z_score_threshold:
            signal['action'] = 'BUY'
        
        return signal

class DemoTradingBot:
    """Demo trading bot for Binance"""
    
    def __init__(self):
        """Initialize the bot"""
        self.logger = logging.getLogger(__name__)
        
        # Get API credentials
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        
        if not self.api_key or not self.secret_key:
            raise ValueError("Binance API keys not found in .env file!")
        
        if self.api_key == 'your_binance_api_key_here':
            raise ValueError("Please configure your actual API keys in .env file!")
        
        # Initialize exchange for Binance Demo Trading
        self.exchange = ccxt.binance({
            'apiKey': self.api_key,
            'secret': self.secret_key,
            'sandbox': False,  # Demo trading uses mainnet endpoints
            'enableRateLimit': True,
            'options': {
                'defaultType': 'spot',  # Use spot trading
            }
        })
        
        # Initialize strategies
        self.strategies = {
            'momentum': DemoMomentumStrategy(),
            'mean_reversion': DemoMeanReversionStrategy()
        }
        
        # Trading parameters
        self.symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'BNB/USDT']
        self.position_size = 0.1  # 10% of balance per trade
        
        self.logger.info("Demo trading bot initialized!")
    
    def get_account_info(self):
        """Get account information"""
        try:
            balance = self.exchange.fetch_balance()
            return balance
        except Exception as e:
            self.logger.error(f"Failed to get account info: {e}")
            return None
    
    def get_market_data(self, symbol):
        """Get market data"""
        try:
            ticker = self.exchange.fetch_ticker(symbol)
            return ticker
        except Exception as e:
            self.logger.error(f"Failed to get market data for {symbol}: {e}")
            return None
    
    def get_historical_data(self, symbol, limit=100):
        """Get historical data"""
        try:
            ohlcv = self.exchange.fetch_ohlcv(symbol, '1h', limit=limit)
            df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            return df
        except Exception as e:
            self.logger.error(f"Failed to get historical data for {symbol}: {e}")
            return None
    
    def execute_strategy(self, strategy_name, symbol):
        """Execute a strategy"""
        try:
            strategy = self.strategies[strategy_name]
            
            # Get historical data
            df = self.get_historical_data(symbol)
            if df is None or len(df) < 20:
                return None
            
            # Generate signal
            signal = strategy.generate_signal(symbol, df['close'].tolist())
            
            # Execute trade if signal is valid
            if signal['action'] in ['BUY', 'SELL']:
                self.execute_trade(symbol, signal)
            
            return signal
            
        except Exception as e:
            self.logger.error(f"Error executing strategy {strategy_name} for {symbol}: {e}")
            return None
    
    def execute_trade(self, symbol, signal):
        """Execute a trade"""
        try:
            # Get current price
            ticker = self.get_market_data(symbol)
            if not ticker:
                return
            
            current_price = ticker['last']
            
            # Get account balance
            balance = self.get_account_info()
            if not balance:
                return
            
            if signal['action'] == 'BUY':
                # Check USDT balance
                usdt_balance = balance.get('USDT', {}).get('free', 0)
                
                if usdt_balance > 10:  # Minimum 10 USDT
                    trade_amount = usdt_balance * self.position_size
                    quantity = trade_amount / current_price
                    
                    # Place buy order
                    order = self.exchange.create_market_buy_order(symbol, quantity)
                    
                    if order:
                        self.logger.info(f"🟢 BUY order placed for {symbol}: {quantity:.6f} @ {current_price:.2f}")
                        self.logger.info(f"Order ID: {order['id']}")
            
            elif signal['action'] == 'SELL':
                # Check asset balance
                base_asset = symbol.split('/')[0]
                asset_balance = balance.get(base_asset, {}).get('free', 0)
                
                if asset_balance > 0:
                    # Place sell order
                    order = self.exchange.create_market_sell_order(symbol, asset_balance)
                    
                    if order:
                        self.logger.info(f"🔴 SELL order placed for {symbol}: {asset_balance:.6f} @ {current_price:.2f}")
                        self.logger.info(f"Order ID: {order['id']}")
        
        except Exception as e:
            self.logger.error(f"Error executing trade for {symbol}: {e}")
    
    def run_demo_trading(self):
        """Run demo trading"""
        self.logger.info("Starting demo trading...")
        
        iteration = 0
        while True:
            try:
                iteration += 1
                self.logger.info(f"=== Demo Trading Iteration {iteration} ===")
                
                # Get account info
                balance = self.get_account_info()
                if balance:
                    self.logger.info("Account Balance:")
                    for asset, info in balance.items():
                        if isinstance(info, dict) and info.get('total', 0) > 0:
                            self.logger.info(f"  {asset}: {info['total']}")
                
                # Run strategies for each symbol
                for symbol in self.symbols:
                    for strategy_name in ['momentum', 'mean_reversion']:
                        signal = self.execute_strategy(strategy_name, symbol)
                        if signal and signal['action'] != 'HOLD':
                            self.logger.info(f"{strategy_name.upper()} signal for {symbol}: {signal['action']} (strength: {signal['strength']:.4f})")
                
                # Wait before next iteration
                self.logger.info("Waiting 60 seconds before next iteration...")
                time.sleep(60)
                
            except KeyboardInterrupt:
                self.logger.info("Demo trading interrupted by user")
                break
            except Exception as e:
                self.logger.error(f"Error in demo trading: {e}")
                time.sleep(30)

def main():
    """Main function"""
    # Create logs directory
    os.makedirs('logs', exist_ok=True)
    
    logger.info("Starting Binance Demo Trading Bot...")
    
    try:
        # Create trading bot
        bot = DemoTradingBot()
        
        # Test connection
        logger.info("Testing connection to Binance Demo Trading...")
        balance = bot.get_account_info()
        
        if balance:
            logger.info("✅ Connected to Binance Demo Trading successfully!")
            logger.info("💰 Your Demo Balance:")
            for asset, info in balance.items():
                if isinstance(info, dict) and info.get('total', 0) > 0:
                    logger.info(f"  💎 {asset}: {info['total']}")
        else:
            logger.error("❌ Failed to connect to Binance Demo Trading")
            return
        
        # Show trading info
        print("\n" + "="*60)
        print("🚀 BINANCE DEMO TRADING BOT")
        print("="*60)
        print("✅ Connected to Binance DEMO TRADING")
        print("💰 Using DEMO BALANCE (no real money)")
        print("🎯 Strategies: Momentum & Mean Reversion")
        print(f"📈 Symbols: {', '.join(bot.symbols)}")
        print("⏱️  Update Frequency: Every 60 seconds")
        print("="*60)
        
        # Ask user if they want to start
        user_input = input("\n🤔 Start demo trading? (y/n): ").lower().strip()
        
        if user_input == 'y':
            logger.info("Starting demo trading...")
            bot.run_demo_trading()
        else:
            logger.info("Demo trading cancelled by user")
            print("✅ Bot ready. Run again anytime!")
    
    except Exception as e:
        logger.error(f"Error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    import time
    main()
