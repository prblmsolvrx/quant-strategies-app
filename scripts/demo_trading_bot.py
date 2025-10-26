#!/usr/bin/env python3
"""
demo Trading Script for Binance Testnet
Runs algorithmic trading strategies on Binance testnet using your API keys
"""

import os
import asyncio
import logging
from datetime import datetime
from typing import Dict, List, Optional
import pandas as pd
import numpy as np

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Import our trading system components
from src.infrastructure.logging_system import get_logger
from src.exchange_integration.exchange_manager import ExchangeManager
from src.strategies.momentum.momentum_strategy import MomentumStrategy
from src.strategies.mean_reversion.mean_reversion_strategy import MeanReversionStrategy
from src.strategies.statistical_arbitrage.pairs_trading_cointegration import CointegrationPairsTrading

# Initialize logger
logger = get_logger(__name__)

class demoTradingBot:
    """demo trading bot for Binance testnet"""
    
    def __init__(self):
        """Initialize the trading bot"""
        self.logger = get_logger(__name__)
        
        # Load API credentials
        self.api_key = os.getenv('BINANCE_API_KEY')
        self.secret_key = os.getenv('BINANCE_SECRET_KEY')
        
        if not self.api_key or not self.secret_key:
            raise ValueError("Binance DEMO API keys not found in .env file!")
        
        # Initialize exchange manager
        self.exchange_manager = ExchangeManager()
        
        # Initialize strategies
        self.strategies = {
            'momentum': MomentumStrategy(lookback_period=20, threshold=0.02),
            'mean_reversion': MeanReversionStrategy(lookback_period=20, z_score_threshold=2.0),
            'pairs_trading': CointegrationPairsTrading(entry_threshold=2.0, exit_threshold=0.5)
        }
        
        # Trading parameters
        self.symbols = ['BTCUSDT', 'ETHUSDT', 'ADAUSDT', 'BNBUSDT']
        self.position_size = 0.1  # 10% of portfolio per trade
        self.max_positions = 3
        
        self.logger.info("demo trading bot initialized successfully!")
    
    async def initialize_exchange(self):
        """Initialize connection to Binance testnet"""
        try:
            await self.exchange_manager.connect_exchange(
                exchange_name='binance',
                api_key=self.api_key,
                secret_key=self.secret_key,
                testnet=True
            )
            self.logger.info("Connected to Binance testnet successfully!")
            return True
        except Exception as e:
            self.logger.error(f"Failed to connect to Binance testnet: {e}")
            return False
    
    async def get_account_info(self):
        """Get account information"""
        try:
            account_info = await self.exchange_manager.get_account_info()
            self.logger.info(f"Account balance: {account_info}")
            return account_info
        except Exception as e:
            self.logger.error(f"Failed to get account info: {e}")
            return None
    
    async def get_market_data(self, symbol: str) -> Optional[Dict]:
        """Get market data for a symbol"""
        try:
            data = await self.exchange_manager.get_market_data(symbol)
            return data
        except Exception as e:
            self.logger.error(f"Failed to get market data for {symbol}: {e}")
            return None
    
    async def execute_strategy(self, strategy_name: str, symbol: str):
        """Execute a specific strategy for a symbol"""
        try:
            strategy = self.strategies[strategy_name]
            
            # Get historical data for the symbol
            historical_data = await self.exchange_manager.get_historical_data(
                symbol=symbol,
                timeframe='1h',
                limit=100
            )
            
            if not historical_data:
                self.logger.warning(f"No historical data available for {symbol}")
                return
            
            # Convert to pandas DataFrame
            df = pd.DataFrame(historical_data)
            df['close'] = pd.to_numeric(df['close'])
            
            # Generate signal based on strategy
            if strategy_name == 'momentum':
                signal = strategy.generate_signal(symbol, df['close'])
            elif strategy_name == 'mean_reversion':
                signal = strategy.generate_signal(symbol, df['close'])
            elif strategy_name == 'pairs_trading':
                # For pairs trading, we need two symbols
                if symbol == 'BTCUSDT':
                    pair_symbol = 'ETHUSDT'
                    pair_data = await self.exchange_manager.get_historical_data(
                        symbol=pair_symbol,
                        timeframe='1h',
                        limit=100
                    )
                    if pair_data:
                        pair_df = pd.DataFrame(pair_data)
                        pair_df['close'] = pd.to_numeric(pair_df['close'])
                        signal = strategy.generate_signal(df['close'], pair_df['close'])
                    else:
                        return
                else:
                    return
            
            # Execute trade if signal is valid
            if signal['action'] in ['BUY', 'SELL']:
                await self.execute_trade(symbol, signal)
            
        except Exception as e:
            self.logger.error(f"Error executing strategy {strategy_name} for {symbol}: {e}")
    
    async def execute_trade(self, symbol: str, signal: Dict):
        """Execute a trade based on signal"""
        try:
            # Get current price
            market_data = await self.get_market_data(symbol)
            if not market_data:
                return
            
            current_price = float(market_data['price'])
            
            # Calculate position size
            account_info = await self.get_account_info()
            if not account_info:
                return
            
            # Get available balance (assuming USDT balance)
            available_balance = float(account_info.get('USDT', {}).get('free', 0))
            
            if signal['action'] == 'BUY' and available_balance > 10:  # Minimum 10 USDT
                # Calculate quantity
                trade_amount = available_balance * self.position_size
                quantity = trade_amount / current_price
                
                # Place buy order
                order = await self.exchange_manager.place_order(
                    symbol=symbol,
                    side='buy',
                    order_type='market',
                    quantity=quantity
                )
                
                if order:
                    self.logger.info(f"BUY order placed for {symbol}: {quantity:.6f} @ {current_price:.2f}")
            
            elif signal['action'] == 'SELL':
                # Check if we have the asset to sell
                asset_symbol = symbol.replace('USDT', '')
                asset_balance = float(account_info.get(asset_symbol, {}).get('free', 0))
                
                if asset_balance > 0:
                    # Place sell order
                    order = await self.exchange_manager.place_order(
                        symbol=symbol,
                        side='sell',
                        order_type='market',
                        quantity=asset_balance
                    )
                    
                    if order:
                        self.logger.info(f"SELL order placed for {symbol}: {asset_balance:.6f} @ {current_price:.2f}")
        
        except Exception as e:
            self.logger.error(f"Error executing trade for {symbol}: {e}")
    
    async def run_trading_loop(self):
        """Main trading loop"""
        self.logger.info("Starting demo trading loop...")
        
        while True:
            try:
                # Get account info
                account_info = await self.get_account_info()
                if account_info:
                    self.logger.info(f"Account status: {account_info}")
                
                # Run strategies for each symbol
                for symbol in self.symbols:
                    for strategy_name in ['momentum', 'mean_reversion']:
                        await self.execute_strategy(strategy_name, symbol)
                
                # Wait before next iteration
                await asyncio.sleep(60)  # Run every minute
                
            except KeyboardInterrupt:
                self.logger.info("Trading loop interrupted by user")
                break
            except Exception as e:
                self.logger.error(f"Error in trading loop: {e}")
                await asyncio.sleep(30)  # Wait 30 seconds before retrying
    
    async def run_backtest(self, strategy_name: str, symbol: str):
        """Run a backtest for demonstration"""
        try:
            strategy = self.strategies[strategy_name]
            
            # Get historical data
            historical_data = await self.exchange_manager.get_historical_data(
                symbol=symbol,
                timeframe='1h',
                limit=1000
            )
            
            if not historical_data:
                self.logger.warning(f"No historical data available for {symbol}")
                return
            
            # Convert to DataFrame
            df = pd.DataFrame(historical_data)
            df['close'] = pd.to_numeric(df['close'])
            
            # Run backtest
            results = strategy.backtest(df)
            
            self.logger.info(f"Backtest results for {strategy_name} on {symbol}:")
            self.logger.info(f"Total Return: {results['metrics']['total_return']:.2%}")
            self.logger.info(f"Sharpe Ratio: {results['metrics']['sharpe_ratio']:.2f}")
            self.logger.info(f"Max Drawdown: {results['metrics']['max_drawdown']:.2%}")
            self.logger.info(f"Total Trades: {results['metrics']['total_trades']}")
            
            return results
            
        except Exception as e:
            self.logger.error(f"Error running backtest: {e}")
            return None

async def main():
    """Main function"""
    # Set up logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s | %(levelname)s | %(name)s | %(message)s',
        handlers=[
            logging.FileHandler('logs/demo_trading.log'),
            logging.StreamHandler()
        ]
    )
    
    logger = get_logger(__name__)
    logger.info("Starting Binance Testnet demo Trading Bot...")
    
    try:
        # Create trading bot
        bot = demoTradingBot()
        
        # Initialize exchange connection
        if not await bot.initialize_exchange():
            logger.error("Failed to initialize exchange connection")
            return
        
        # Get account info
        account_info = await bot.get_account_info()
        if account_info:
            logger.info(f"Account connected successfully: {account_info}")
        
        # Run a quick backtest first
        logger.info("Running backtest demonstration...")
        await bot.run_backtest('momentum', 'BTCUSDT')
        
        # Ask user if they want to start demo trading
        print("\n" + "="*60)
        print("🚀 BINANCE TESTNET demo TRADING BOT READY!")
        print("="*60)
        print(f"📊 Account Status: Connected")
        print(f"💰 Available Balance: {account_info}")
        print(f"🎯 Strategies: Momentum, Mean Reversion, Pairs Trading")
        print(f"📈 Symbols: {', '.join(bot.symbols)}")
        print("="*60)
        
        user_input = input("\n🤔 Do you want to start demo trading? (y/n): ").lower().strip()
        
        if user_input == 'y':
            logger.info("Starting demo trading...")
            await bot.run_trading_loop()
        else:
            logger.info("demo trading cancelled by user")
            print("✅ Bot initialized successfully. You can run demo trading anytime!")
    
    except Exception as e:
        logger.error(f"Error in main: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    # Create logs directory if it doesn't exist
    os.makedirs('logs', exist_ok=True)
    
    # Run the bot
    asyncio.run(main())
