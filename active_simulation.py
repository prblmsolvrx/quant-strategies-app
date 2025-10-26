#!/usr/bin/env python3
"""
Active Simulation Trading Bot - More Volatile Demo
"""

import os
import time
import logging
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('logs/active_simulation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ActiveMomentumStrategy:
    """More sensitive momentum strategy"""
    
    def __init__(self, lookback_period=10, threshold=0.01):  # Lower threshold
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

class ActiveMeanReversionStrategy:
    """More sensitive mean reversion strategy"""
    
    def __init__(self, lookback_period=10, z_score_threshold=1.5):  # Lower threshold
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

class ActiveSimulationBot:
    """Active simulation bot with more volatile data"""
    
    def __init__(self):
        """Initialize the bot"""
        self.logger = logging.getLogger(__name__)
        
        # Initialize strategies with lower thresholds
        self.strategies = {
            'momentum': ActiveMomentumStrategy(threshold=0.01),  # 1% threshold
            'mean_reversion': ActiveMeanReversionStrategy(z_score_threshold=1.5)  # 1.5 z-score
        }
        
        # Trading parameters
        self.symbols = ['BTC/USDT', 'ETH/USDT', 'ADA/USDT', 'BNB/USDT']
        self.position_size = 0.2  # 20% of balance per trade (more aggressive)
        
        # Demo balance
        self.demo_balance = {
            'USDT': 10000.0,
            'BTC': 0.0,
            'ETH': 0.0,
            'ADA': 0.0,
            'BNB': 0.0
        }
        
        # More volatile price data
        self.price_history = {
            'BTC/USDT': [50000],
            'ETH/USDT': [3000],
            'ADA/USDT': [0.5],
            'BNB/USDT': [300]
        }
        
        self.trades = []
        self.portfolio_value_history = []
        
        self.logger.info("Active simulation bot initialized!")
    
    def generate_volatile_price(self, symbol):
        """Generate more volatile price data"""
        current_prices = {
            'BTC/USDT': 50000,
            'ETH/USDT': 3000,
            'ADA/USDT': 0.5,
            'BNB/USDT': 300
        }
        
        if symbol not in self.price_history:
            self.price_history[symbol] = [current_prices[symbol]]
        
        last_price = self.price_history[symbol][-1]
        
        # More volatile changes (±10% instead of ±5%)
        change_percent = random.uniform(-0.10, 0.10)
        new_price = last_price * (1 + change_percent)
        
        # Add some trend persistence
        if len(self.price_history[symbol]) > 1:
            prev_change = (self.price_history[symbol][-1] - self.price_history[symbol][-2]) / self.price_history[symbol][-2]
            # 30% chance to continue trend
            if random.random() < 0.3:
                new_price = last_price * (1 + prev_change * 0.5)
        
        self.price_history[symbol].append(new_price)
        
        # Keep only last 50 prices
        if len(self.price_history[symbol]) > 50:
            self.price_history[symbol] = self.price_history[symbol][-50:]
        
        return new_price
    
    def execute_strategy(self, strategy_name, symbol):
        """Execute a strategy"""
        try:
            strategy = self.strategies[strategy_name]
            
            # Generate new price
            self.generate_volatile_price(symbol)
            prices = self.price_history[symbol]
            
            if len(prices) < 10:
                return None
            
            # Generate signal
            signal = strategy.generate_signal(symbol, prices)
            
            # Execute trade if signal is valid
            if signal['action'] in ['BUY', 'SELL']:
                self.execute_trade(symbol, signal)
            
            return signal
            
        except Exception as e:
            self.logger.error(f"Error executing strategy {strategy_name} for {symbol}: {e}")
            return None
    
    def execute_trade(self, symbol, signal):
        """Execute a simulated trade"""
        try:
            current_price = self.price_history[symbol][-1]
            base_asset = symbol.split('/')[0]
            
            if signal['action'] == 'BUY':
                usdt_balance = self.demo_balance['USDT']
                
                if usdt_balance > 100:
                    trade_amount = usdt_balance * self.position_size
                    quantity = trade_amount / current_price
                    
                    self.demo_balance['USDT'] -= trade_amount
                    self.demo_balance[base_asset] += quantity
                    
                    trade = {
                        'timestamp': datetime.now(),
                        'symbol': symbol,
                        'action': 'BUY',
                        'quantity': quantity,
                        'price': current_price,
                        'value': trade_amount,
                        'strategy': 'momentum' if 'momentum' in str(signal) else 'mean_reversion'
                    }
                    self.trades.append(trade)
                    
                    print(f"🟢 BUY: {quantity:.6f} {base_asset} @ ${current_price:.2f} = ${trade_amount:.2f}")
            
            elif signal['action'] == 'SELL':
                asset_balance = self.demo_balance[base_asset]
                
                if asset_balance > 0:
                    trade_value = asset_balance * current_price
                    self.demo_balance[base_asset] = 0
                    self.demo_balance['USDT'] += trade_value
                    
                    trade = {
                        'timestamp': datetime.now(),
                        'symbol': symbol,
                        'action': 'SELL',
                        'quantity': asset_balance,
                        'price': current_price,
                        'value': trade_value,
                        'strategy': 'momentum' if 'momentum' in str(signal) else 'mean_reversion'
                    }
                    self.trades.append(trade)
                    
                    print(f"🔴 SELL: {asset_balance:.6f} {base_asset} @ ${current_price:.2f} = ${trade_value:.2f}")
        
        except Exception as e:
            self.logger.error(f"Error executing trade for {symbol}: {e}")
    
    def calculate_portfolio_value(self):
        """Calculate total portfolio value"""
        total_value = self.demo_balance['USDT']
        
        for symbol in self.symbols:
            base_asset = symbol.split('/')[0]
            if base_asset in self.demo_balance and self.demo_balance[base_asset] > 0:
                current_price = self.price_history[symbol][-1]
                total_value += self.demo_balance[base_asset] * current_price
        
        return total_value
    
    def run_active_simulation(self, duration_minutes=3):
        """Run active simulation"""
        self.logger.info(f"Starting active simulation for {duration_minutes} minutes...")
        
        start_time = datetime.now()
        end_time = start_time + timedelta(minutes=duration_minutes)
        iteration = 0
        
        print("\n" + "="*60)
        print("🎮 ACTIVE SIMULATION TRADING BOT")
        print("="*60)
        print("✅ Using volatile simulated data")
        print("💰 Starting balance: $10,000 USDT")
        print("🎯 Strategies: Momentum (1%) & Mean Reversion (1.5σ)")
        print(f"📈 Symbols: {', '.join(self.symbols)}")
        print("⏱️  Update frequency: Every 15 seconds")
        print("="*60)
        
        while datetime.now() < end_time:
            try:
                iteration += 1
                
                # Show current portfolio
                portfolio_value = self.calculate_portfolio_value()
                self.portfolio_value_history.append(portfolio_value)
                
                print(f"\n💰 Portfolio Value: ${portfolio_value:.2f}")
                print("📊 Current Holdings:")
                for asset, balance in self.demo_balance.items():
                    if balance > 0:
                        print(f"  💎 {asset}: {balance:.6f}")
                
                # Show current prices
                print("📈 Current Prices:")
                for symbol in self.symbols:
                    current_price = self.price_history[symbol][-1]
                    print(f"  {symbol}: ${current_price:.2f}")
                
                # Run strategies
                signals_generated = 0
                for symbol in self.symbols:
                    for strategy_name in ['momentum', 'mean_reversion']:
                        signal = self.execute_strategy(strategy_name, symbol)
                        if signal and signal['action'] != 'HOLD':
                            print(f"📈 {strategy_name.upper()} signal for {symbol}: {signal['action']} (strength: {signal['strength']:.4f})")
                            signals_generated += 1
                
                if signals_generated == 0:
                    print("⏳ No trading signals generated this iteration")
                
                # Show recent trades
                if self.trades:
                    print(f"\n📋 Recent Trades ({len(self.trades)} total):")
                    for trade in self.trades[-2:]:  # Show last 2 trades
                        print(f"  {trade['action']} {trade['quantity']:.6f} {trade['symbol'].split('/')[0]} @ ${trade['price']:.2f}")
                
                time.sleep(15)  # 15 seconds between iterations
                
            except KeyboardInterrupt:
                self.logger.info("Simulation interrupted by user")
                break
            except Exception as e:
                self.logger.error(f"Error in simulation: {e}")
                time.sleep(5)
        
        # Show final results
        self.show_final_results()
    
    def show_final_results(self):
        """Show final results"""
        print("\n" + "="*60)
        print("📊 FINAL SIMULATION RESULTS")
        print("="*60)
        
        final_value = self.calculate_portfolio_value()
        initial_value = 10000
        total_return = (final_value - initial_value) / initial_value
        
        print(f"💰 Initial Value: ${initial_value:.2f}")
        print(f"💰 Final Value: ${final_value:.2f}")
        print(f"📈 Total Return: {total_return:.2%}")
        
        if self.trades:
            buy_trades = [t for t in self.trades if t['action'] == 'BUY']
            sell_trades = [t for t in self.trades if t['action'] == 'SELL']
            
            print(f"\n📋 Trading Statistics:")
            print(f"  Total Trades: {len(self.trades)}")
            print(f"  Buy Orders: {len(buy_trades)}")
            print(f"  Sell Orders: {len(sell_trades)}")
            
            # Show strategy breakdown
            momentum_trades = [t for t in self.trades if 'momentum' in t['strategy']]
            mean_reversion_trades = [t for t in self.trades if 'mean_reversion' in t['strategy']]
            
            print(f"  Momentum Trades: {len(momentum_trades)}")
            print(f"  Mean Reversion Trades: {len(mean_reversion_trades)}")
        
        print("="*60)

def main():
    """Main function"""
    os.makedirs('logs', exist_ok=True)
    
    logger.info("Starting Active Simulation Trading Bot...")
    
    try:
        bot = ActiveSimulationBot()
        
        print("🎮 Active Simulation Trading Bot")
        print("=" * 50)
        print("This bot uses more volatile data to generate trading signals")
        print("Perfect for testing strategy behavior!")
        print()
        
        duration = input("⏱️  How many minutes to simulate? (default: 3): ").strip()
        duration = int(duration) if duration.isdigit() else 3
        
        print(f"\n🚀 Starting {duration}-minute active simulation...")
        bot.run_active_simulation(duration)
        
    except Exception as e:
        logger.error(f"Error: {e}")
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
