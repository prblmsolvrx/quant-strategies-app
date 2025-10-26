# Code Examples

## The Ultimate Algorithmic Trading Encyclopedia - Code Examples

This directory contains comprehensive code examples demonstrating how to use the Ultimate Algorithmic Trading Encyclopedia for various trading strategies and applications.

---

## 📚 **Table of Contents**

1. [Basic Examples](#basic-examples)
2. [Strategy Examples](#strategy-examples)
3. [Backtesting Examples](#backtesting-examples)
4. [Exchange Integration Examples](#exchange-integration-examples)
5. [Advanced Examples](#advanced-examples)
6. [Production Examples](#production-examples)

---

## 🚀 **Basic Examples**

### **Example 1: Simple Pairs Trading**

```python
"""
Simple Pairs Trading Example
This example demonstrates how to implement a basic pairs trading strategy
using cointegration between two stocks.
"""

import pandas as pd
import numpy as np
from src.strategies.statistical_arbitrage.pairs_trading_cointegration import CointegrationPairsTrading
from src.infrastructure.data_management import DataManager

def main():
    # Initialize data manager
    dm = DataManager()
    
    # Fetch data for AAPL and MSFT
    symbols = ['AAPL', 'MSFT']
    data = dm.fetch_data(symbols, '2020-01-01', '2023-12-31')
    
    # Initialize pairs trading strategy
    strategy = CointegrationPairsTrading(
        entry_threshold=2.0,
        exit_threshold=0.5,
        window=252
    )
    
    # Find cointegrated pairs
    pairs = strategy.find_cointegrated_pairs(data, p_value_threshold=0.05)
    print(f"Found {len(pairs)} cointegrated pairs")
    
    # Generate signals for the first pair
    if pairs:
        pair = pairs[0]
        s1_data = data[pair['s1']]['close']
        s2_data = data[pair['s2']]['close']
        
        signals = strategy.generate_signals(s1_data, s2_data)
        print(f"Generated {len(signals)} signals")
        
        # Backtest strategy
        results = strategy.backtest_strategy(data, initial_capital=100000)
        
        # Print results
        print(f"Total Return: {results['total_return']:.2%}")
        print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
        print(f"Max Drawdown: {results['max_drawdown']:.2%}")

if __name__ == "__main__":
    main()
```

### **Example 2: Momentum Strategy**

```python
"""
Momentum Strategy Example
This example demonstrates how to implement a momentum trading strategy
using moving averages and trend following.
"""

import pandas as pd
import numpy as np
from src.strategies.momentum.momentum_strategy import MomentumStrategy
from src.infrastructure.data_management import DataManager

def main():
    # Initialize data manager
    dm = DataManager()
    
    # Fetch data for SPY
    data = dm.fetch_data(['SPY'], '2020-01-01', '2023-12-31')
    
    # Initialize momentum strategy
    strategy = MomentumStrategy(
        lookback_period=20,
        threshold=0.02,
        rebalance_frequency="daily"
    )
    
    # Calculate momentum
    momentum = strategy.calculate_momentum(data['SPY'])
    
    # Generate signals
    signals = strategy.generate_signals(momentum)
    
    # Backtest strategy
    results = strategy.backtest_strategy(data, initial_capital=100000)
    
    # Print results
    print(f"Total Return: {results['total_return']:.2%}")
    print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {results['max_drawdown']:.2%}")
    print(f"Win Rate: {results['win_rate']:.2%}")

if __name__ == "__main__":
    main()
```

### **Example 3: Mean Reversion Strategy**

```python
"""
Mean Reversion Strategy Example
This example demonstrates how to implement a mean reversion strategy
using RSI and Bollinger Bands.
"""

import pandas as pd
import numpy as np
from src.strategies.mean_reversion.mean_reversion_strategy import MeanReversionStrategy
from src.infrastructure.data_management import DataManager

def main():
    # Initialize data manager
    dm = DataManager()
    
    # Fetch data for QQQ
    data = dm.fetch_data(['QQQ'], '2020-01-01', '2023-12-31')
    
    # Initialize mean reversion strategy
    strategy = MeanReversionStrategy(
        lookback_period=20,
        entry_threshold=2.0,
        exit_threshold=0.5
    )
    
    # Calculate mean reversion signals
    signals = strategy.calculate_mean_reversion_signals(data['QQQ'])
    
    # Generate trading signals
    trading_signals = strategy.generate_signals(data['QQQ'])
    
    # Backtest strategy
    results = strategy.backtest_strategy(data, initial_capital=100000)
    
    # Print results
    print(f"Total Return: {results['total_return']:.2%}")
    print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {results['max_drawdown']:.2%}")
    print(f"Profit Factor: {results['profit_factor']:.2f}")

if __name__ == "__main__":
    main()
```

---

## 📈 **Strategy Examples**

### **Example 4: Multi-Strategy Portfolio**

```python
"""
Multi-Strategy Portfolio Example
This example demonstrates how to implement a portfolio of multiple strategies
with proper risk management and diversification.
"""

import pandas as pd
import numpy as np
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from src.backtesting.core.strategy_adapters import StrategyConfig
from src.infrastructure.mathematical_foundations import calculate_portfolio_metrics

def main():
    # Initialize backtesting framework
    framework = ComprehensiveBacktestingFramework(
        initial_cash=1000000,
        commission=0.001,
        slippage=0.0005
    )
    
    # Define strategy configurations
    strategy_configs = [
        StrategyConfig(
            strategy_name="Pairs Trading AAPL-MSFT",
            strategy_type="statistical_arbitrage",
            symbols=["AAPL", "MSFT"],
            parameters={'window': 20, 'entry_threshold': 2.0, 'exit_threshold': 0.5}
        ),
        StrategyConfig(
            strategy_name="Momentum SPY",
            strategy_type="momentum",
            symbols=["SPY"],
            parameters={'lookback': 20, 'threshold': 0.02}
        ),
        StrategyConfig(
            strategy_name="Mean Reversion QQQ",
            strategy_type="mean_reversion",
            symbols=["QQQ"],
            parameters={'sma_window': 20, 'rsi_period': 14}
        ),
        StrategyConfig(
            strategy_name="Market Making BTC",
            strategy_type="market_making",
            symbols=["BTC-USD"],
            parameters={'spread_bps': 10, 'inventory_limit': 1000}
        )
    ]
    
    # Run backtests for all strategies
    results = framework.run_all_strategies_backtest(strategy_configs)
    
    # Generate comprehensive report
    report = framework.generate_comprehensive_report(results)
    
    # Print portfolio summary
    print("=== MULTI-STRATEGY PORTFOLIO RESULTS ===")
    print(f"Total strategies: {report['summary']['total_strategies']}")
    print(f"Success rate: {report['summary']['success_rate']:.2%}")
    print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
    print(f"Average max drawdown: {report['summary']['average_max_drawdown']:.2%}")
    print(f"Best strategy: {report['summary']['best_performing_strategy']}")
    
    # Print individual strategy results
    print("\n=== INDIVIDUAL STRATEGY RESULTS ===")
    for strategy_name, result in results.items():
        if result:
            metrics = result['metrics']
            print(f"{strategy_name}:")
            print(f"  Sharpe Ratio: {metrics.sharpe_ratio:.3f}")
            print(f"  Total Return: {metrics.total_return:.2%}")
            print(f"  Max Drawdown: {metrics.max_drawdown:.2%}")
            print(f"  Win Rate: {metrics.win_rate:.2%}")
            print()

if __name__ == "__main__":
    main()
```

### **Example 5: Advanced Statistical Arbitrage**

```python
"""
Advanced Statistical Arbitrage Example
This example demonstrates advanced statistical arbitrage techniques
including PCA, Kalman filtering, and regime switching.
"""

import pandas as pd
import numpy as np
from src.strategies.statistical_arbitrage.pca_strategy import PCAStrategy
from src.strategies.statistical_arbitrage.kalman_filter_strategy import KalmanFilterStrategy
from src.strategies.statistical_arbitrage.regime_switching_strategy import RegimeSwitchingStrategy
from src.infrastructure.data_management import DataManager

def main():
    # Initialize data manager
    dm = DataManager()
    
    # Fetch data for multiple stocks
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'NVDA', 'META', 'NFLX']
    data = dm.fetch_data(symbols, '2020-01-01', '2023-12-31')
    
    # Initialize strategies
    pca_strategy = PCAStrategy(n_components=3, entry_threshold=2.0)
    kalman_strategy = KalmanFilterStrategy(entry_threshold=2.0, exit_threshold=0.5)
    regime_strategy = RegimeSwitchingStrategy(n_regimes=2, entry_threshold=2.0)
    
    # Run PCA strategy
    print("=== PCA STRATEGY ===")
    pca_results = pca_strategy.backtest_strategy(data, initial_capital=100000)
    print(f"Total Return: {pca_results['total_return']:.2%}")
    print(f"Sharpe Ratio: {pca_results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {pca_results['max_drawdown']:.2%}")
    
    # Run Kalman filter strategy
    print("\n=== KALMAN FILTER STRATEGY ===")
    kalman_results = kalman_strategy.backtest_strategy(data, initial_capital=100000)
    print(f"Total Return: {kalman_results['total_return']:.2%}")
    print(f"Sharpe Ratio: {kalman_results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {kalman_results['max_drawdown']:.2%}")
    
    # Run regime switching strategy
    print("\n=== REGIME SWITCHING STRATEGY ===")
    regime_results = regime_strategy.backtest_strategy(data, initial_capital=100000)
    print(f"Total Return: {regime_results['total_return']:.2%}")
    print(f"Sharpe Ratio: {regime_results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {regime_results['max_drawdown']:.2%}")

if __name__ == "__main__":
    main()
```

---

## 🧪 **Backtesting Examples**

### **Example 6: Comprehensive Backtesting**

```python
"""
Comprehensive Backtesting Example
This example demonstrates comprehensive backtesting with all metrics
and detailed analysis.
"""

import pandas as pd
import numpy as np
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from src.backtesting.metrics.comprehensive_metrics import QuantitativeMetricsCalculator
from src.backtesting.reporting.comprehensive_reports import ComprehensiveReportGenerator
from src.backtesting.core.strategy_adapters import StrategyConfig

def main():
    # Initialize backtesting framework
    framework = ComprehensiveBacktestingFramework(
        initial_cash=100000,
        commission=0.001,
        slippage=0.0005
    )
    
    # Define strategy configurations
    strategy_configs = [
        StrategyConfig(
            strategy_name="Pairs Trading AAPL-MSFT",
            strategy_type="statistical_arbitrage",
            symbols=["AAPL", "MSFT"],
            parameters={'window': 20, 'entry_threshold': 2.0, 'exit_threshold': 0.5}
        ),
        StrategyConfig(
            strategy_name="Momentum SPY",
            strategy_type="momentum",
            symbols=["SPY"],
            parameters={'lookback': 20, 'threshold': 0.02}
        ),
        StrategyConfig(
            strategy_name="Mean Reversion QQQ",
            strategy_type="mean_reversion",
            symbols=["QQQ"],
            parameters={'sma_window': 20, 'rsi_period': 14}
        )
    ]
    
    # Run comprehensive backtesting
    results = framework.run_all_strategies_backtest(strategy_configs)
    
    # Generate comprehensive report
    report = framework.generate_comprehensive_report(results)
    
    # Print detailed results
    print("=== COMPREHENSIVE BACKTESTING RESULTS ===")
    print(f"Total strategies tested: {report['summary']['total_strategies']}")
    print(f"Successful backtests: {report['summary']['successful_backtests']}")
    print(f"Failed backtests: {report['summary']['failed_backtests']}")
    print(f"Success rate: {report['summary']['success_rate']:.2%}")
    print(f"Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
    print(f"Average max drawdown: {report['summary']['average_max_drawdown']:.2%}")
    print(f"Best strategy: {report['summary']['best_performing_strategy']}")
    print(f"Worst strategy: {report['summary']['worst_performing_strategy']}")
    
    # Print strategy rankings
    print("\n=== STRATEGY RANKINGS BY SHARPE RATIO ===")
    for i, (strategy, sharpe) in enumerate(report['strategy_rankings']['by_sharpe_ratio'][:5]):
        print(f"{i+1}. {strategy}: {sharpe:.3f}")
    
    # Print risk analysis
    print("\n=== RISK ANALYSIS ===")
    print(f"High risk strategies: {len(report['risk_analysis']['high_risk_strategies'])}")
    print(f"Risk distribution: {report['risk_analysis']['risk_distribution']}")
    
    # Print recommendations
    print("\n=== RECOMMENDATIONS ===")
    print("Top strategies:")
    for rec in report['recommendations']['top_strategies']:
        print(f"  - {rec}")
    
    print("Risk warnings:")
    for warning in report['recommendations']['risk_warnings']:
        print(f"  - {warning}")

if __name__ == "__main__":
    main()
```

### **Example 7: Automated Backtesting Pipeline**

```python
"""
Automated Backtesting Pipeline Example
This example demonstrates how to set up and run an automated
backtesting pipeline with scheduling and reporting.
"""

import yaml
from src.backtesting.automated_pipeline import AutomatedBacktestingPipeline, PipelineConfig

def create_strategies_config():
    """Create strategies configuration file"""
    strategies_config = {
        'strategies': [
            {
                'name': 'Pairs Trading AAPL-MSFT',
                'type': 'statistical_arbitrage',
                'symbols': ['AAPL', 'MSFT'],
                'parameters': {
                    'window': 20,
                    'entry_threshold': 2.0,
                    'exit_threshold': 0.5
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'Momentum SPY',
                'type': 'momentum',
                'symbols': ['SPY'],
                'parameters': {
                    'lookback': 20,
                    'threshold': 0.02
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            },
            {
                'name': 'Mean Reversion QQQ',
                'type': 'mean_reversion',
                'symbols': ['QQQ'],
                'parameters': {
                    'sma_window': 20,
                    'rsi_period': 14,
                    'oversold_threshold': 30,
                    'overbought_threshold': 70
                },
                'start_date': '2020-01-01',
                'end_date': '2023-12-31',
                'initial_capital': 100000
            }
        ]
    }
    
    # Save configuration
    with open('config/strategies.yaml', 'w') as f:
        yaml.dump(strategies_config, f, default_flow_style=False)

def main():
    # Create strategies configuration
    create_strategies_config()
    
    # Pipeline configuration
    config = PipelineConfig(
        pipeline_name="Daily Backtesting Pipeline",
        strategies_config_file="config/strategies.yaml",
        output_directory="backtesting/results",
        schedule_frequency="daily",
        max_workers=2,
        enable_parallel_processing=True,
        enable_email_reports=False,
        enable_webhook_notifications=False,
        risk_free_rate=0.02,
        benchmark_symbol="SPY",
        min_data_points=252,
        max_strategies_per_run=10
    )
    
    # Initialize pipeline
    pipeline = AutomatedBacktestingPipeline(config)
    
    # Run pipeline once
    print("Running automated backtesting pipeline...")
    results = pipeline.run_full_pipeline()
    
    if 'error' not in results:
        print("✅ Pipeline completed successfully!")
        print(f"Execution time: {results['execution_time']:.2f} seconds")
        print(f"Total strategies: {results['total_strategies']}")
        print(f"Successful backtests: {results['successful_backtests']}")
        print(f"Failed backtests: {results['failed_backtests']}")
        
        # Print top strategies
        print("\n=== TOP STRATEGIES BY SHARPE RATIO ===")
        sorted_results = sorted(results['results'], key=lambda x: x.sharpe_ratio, reverse=True)
        for i, result in enumerate(sorted_results[:5]):
            print(f"{i+1}. {result.strategy_name}: {result.sharpe_ratio:.3f}")
    else:
        print(f"❌ Pipeline failed: {results['error']}")

if __name__ == "__main__":
    main()
```

---

## 🔗 **Exchange Integration Examples**

### **Example 8: Multi-Exchange Trading**

```python
"""
Multi-Exchange Trading Example
This example demonstrates how to trade across multiple exchanges
with arbitrage detection and execution.
"""

import asyncio
import pandas as pd
from src.exchange_integration.exchange_manager import ExchangeManager
from src.exchange_integration.api_key_manager import APIKeyManager

async def main():
    # Initialize exchange manager
    manager = ExchangeManager()
    
    # Initialize API key manager
    akm = APIKeyManager()
    
    # Get exchange clients
    binance_client = manager.get_exchange_client('binance')
    coinbase_client = manager.get_exchange_client('coinbase')
    kraken_client = manager.get_exchange_client('kraken')
    
    # Monitor prices across exchanges
    async def monitor_arbitrage_opportunities():
        while True:
            try:
                # Get prices from all exchanges
                binance_price = await binance_client.get_price('BTC/USDT')
                coinbase_price = await coinbase_client.get_price('BTC/USD')
                kraken_price = await kraken_client.get_price('BTC/USD')
                
                # Calculate arbitrage opportunities
                price_diff_binance_coinbase = abs(binance_price - coinbase_price)
                price_diff_binance_kraken = abs(binance_price - kraken_price)
                price_diff_coinbase_kraken = abs(coinbase_price - kraken_price)
                
                # Check for arbitrage opportunities
                threshold = 0.01  # 1% threshold
                
                if price_diff_binance_coinbase > threshold:
                    print(f"Arbitrage opportunity Binance-Coinbase: {price_diff_binance_coinbase:.4f}")
                
                if price_diff_binance_kraken > threshold:
                    print(f"Arbitrage opportunity Binance-Kraken: {price_diff_binance_kraken:.4f}")
                
                if price_diff_coinbase_kraken > threshold:
                    print(f"Arbitrage opportunity Coinbase-Kraken: {price_diff_coinbase_kraken:.4f}")
                
                # Wait before next check
                await asyncio.sleep(1)
                
            except Exception as e:
                print(f"Error monitoring arbitrage: {e}")
                await asyncio.sleep(5)
    
    # Run arbitrage monitoring
    await monitor_arbitrage_opportunities()

if __name__ == "__main__":
    asyncio.run(main())
```

### **Example 9: Order Management System**

```python
"""
Order Management System Example
This example demonstrates comprehensive order management
across multiple exchanges with risk controls.
"""

import asyncio
from src.infrastructure.order_management import OrderManager, OrderType, OrderSide
from src.exchange_integration.exchange_manager import ExchangeManager

async def main():
    # Initialize order manager
    order_manager = OrderManager()
    
    # Initialize exchange manager
    exchange_manager = ExchangeManager()
    
    # Get exchange clients
    binance_client = exchange_manager.get_exchange_client('binance')
    coinbase_client = exchange_manager.get_exchange_client('coinbase')
    
    # Place orders on multiple exchanges
    async def place_orders():
        # Place order on Binance
        binance_order = await order_manager.place_order(
            exchange='binance',
            symbol='BTC/USDT',
            side=OrderSide.BUY,
            quantity=0.1,
            order_type=OrderType.LIMIT,
            price=50000.0
        )
        
        print(f"Binance order placed: {binance_order}")
        
        # Place order on Coinbase
        coinbase_order = await order_manager.place_order(
            exchange='coinbase',
            symbol='BTC/USD',
            side=OrderSide.BUY,
            quantity=0.1,
            order_type=OrderType.LIMIT,
            price=50000.0
        )
        
        print(f"Coinbase order placed: {coinbase_order}")
        
        # Monitor order status
        while True:
            binance_status = await order_manager.get_order_status(binance_order)
            coinbase_status = await order_manager.get_order_status(coinbase_order)
            
            print(f"Binance order status: {binance_status}")
            print(f"Coinbase order status: {coinbase_status}")
            
            # Check if orders are filled
            if binance_status == 'filled' and coinbase_status == 'filled':
                print("Both orders filled!")
                break
            
            await asyncio.sleep(1)
    
    # Run order management
    await place_orders()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 🚀 **Advanced Examples**

### **Example 10: Machine Learning Strategy**

```python
"""
Machine Learning Strategy Example
This example demonstrates how to implement a machine learning
trading strategy using LSTM neural networks.
"""

import pandas as pd
import numpy as np
from src.strategies.ml.lstm_strategy import LSTMStrategy
from src.infrastructure.data_management import DataManager
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework

def main():
    # Initialize data manager
    dm = DataManager()
    
    # Fetch data for training and testing
    symbols = ['AAPL', 'MSFT', 'GOOGL', 'AMZN']
    data = dm.fetch_data(symbols, '2018-01-01', '2023-12-31')
    
    # Split data into training and testing
    train_data = data.loc['2018-01-01':'2022-12-31']
    test_data = data.loc['2023-01-01':'2023-12-31']
    
    # Initialize LSTM strategy
    strategy = LSTMStrategy(
        sequence_length=60,
        hidden_units=50,
        dropout_rate=0.2,
        learning_rate=0.001,
        batch_size=32,
        epochs=100
    )
    
    # Train model
    print("Training LSTM model...")
    strategy.train_model(train_data)
    
    # Generate predictions
    print("Generating predictions...")
    predictions = strategy.predict(test_data)
    
    # Generate trading signals
    signals = strategy.generate_signals(predictions)
    
    # Backtest strategy
    print("Backtesting strategy...")
    results = strategy.backtest_strategy(test_data, initial_capital=100000)
    
    # Print results
    print("=== LSTM STRATEGY RESULTS ===")
    print(f"Total Return: {results['total_return']:.2%}")
    print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
    print(f"Max Drawdown: {results['max_drawdown']:.2%}")
    print(f"Win Rate: {results['win_rate']:.2%}")
    print(f"Profit Factor: {results['profit_factor']:.2f}")
    
    # Plot results
    strategy.plot_results(test_data, predictions, signals)

if __name__ == "__main__":
    main()
```

### **Example 11: High-Frequency Trading**

```python
"""
High-Frequency Trading Example
This example demonstrates ultra-low latency trading strategies
with optimized execution and risk management.
"""

import pandas as pd
import numpy as np
import numba
from src.strategies.market_making_hft.avellaneda_stoikov_strategy import AvellanedaStoikovStrategy
from src.infrastructure.high_performance import fast_moving_average, fast_ewma
from src.infrastructure.order_management import OrderManager

@numba.jit(nopython=True)
def ultra_fast_signal_generation(prices, volumes, timestamps):
    """Ultra-fast signal generation using Numba"""
    signals = np.zeros(len(prices))
    
    for i in range(1, len(prices)):
        # Calculate price change
        price_change = (prices[i] - prices[i-1]) / prices[i-1]
        
        # Calculate volume-weighted price
        volume_weight = volumes[i] / (volumes[i] + volumes[i-1])
        
        # Generate signal based on price momentum and volume
        if price_change > 0.001 and volume_weight > 0.6:
            signals[i] = 1  # Buy signal
        elif price_change < -0.001 and volume_weight > 0.6:
            signals[i] = -1  # Sell signal
        else:
            signals[i] = 0  # Hold signal
    
    return signals

def main():
    # Initialize HFT strategy
    strategy = AvellanedaStoikovStrategy(
        risk_aversion=0.1,
        volatility_window=20,
        inventory_limit=1000,
        tick_size=0.01
    )
    
    # Initialize order manager
    order_manager = OrderManager()
    
    # Simulate high-frequency data
    np.random.seed(42)
    n_points = 10000
    prices = 100 + np.cumsum(np.random.normal(0, 0.1, n_points))
    volumes = np.random.exponential(1000, n_points)
    timestamps = pd.date_range('2023-01-01', periods=n_points, freq='1S')
    
    # Generate ultra-fast signals
    signals = ultra_fast_signal_generation(prices, volumes, timestamps)
    
    # Execute HFT strategy
    print("Executing HFT strategy...")
    results = strategy.execute_strategy(
        prices=prices,
        volumes=volumes,
        timestamps=timestamps,
        signals=signals
    )
    
    # Print results
    print("=== HFT STRATEGY RESULTS ===")
    print(f"Total Trades: {results['total_trades']}")
    print(f"Win Rate: {results['win_rate']:.2%}")
    print(f"Average Trade Duration: {results['avg_trade_duration']:.2f} seconds")
    print(f"Total P&L: {results['total_pnl']:.2f}")
    print(f"Sharpe Ratio: {results['sharpe_ratio']:.3f}")
    
    # Plot results
    strategy.plot_results(prices, signals, results)

if __name__ == "__main__":
    main()
```

---

## 🏭 **Production Examples**

### **Example 12: Production Trading System**

```python
"""
Production Trading System Example
This example demonstrates a complete production trading system
with monitoring, alerting, and risk management.
"""

import asyncio
import logging
from datetime import datetime
from src.backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
from src.exchange_integration.exchange_manager import ExchangeManager
from src.infrastructure.order_management import OrderManager
from src.infrastructure.logging_system import get_logger
from src.visualization.trading_visualization import TradingVisualization

class ProductionTradingSystem:
    """Production trading system with comprehensive monitoring"""
    
    def __init__(self):
        self.logger = get_logger("ProductionTradingSystem")
        self.backtesting_framework = ComprehensiveBacktestingFramework()
        self.exchange_manager = ExchangeManager()
        self.order_manager = OrderManager()
        self.visualization = TradingVisualization()
        
        # Risk management parameters
        self.max_position_size = 0.1
        self.max_drawdown_limit = 0.2
        self.max_volatility_limit = 0.3
        
        # Performance tracking
        self.performance_metrics = {}
        self.risk_metrics = {}
        
    async def run_trading_system(self):
        """Run the complete trading system"""
        self.logger.info("Starting production trading system")
        
        try:
            # Initialize exchanges
            await self.initialize_exchanges()
            
            # Run backtesting
            await self.run_backtesting()
            
            # Start live trading
            await self.start_live_trading()
            
        except Exception as e:
            self.logger.error(f"Error in trading system: {e}")
            await self.handle_error(e)
    
    async def initialize_exchanges(self):
        """Initialize exchange connections"""
        self.logger.info("Initializing exchange connections")
        
        # Test connections
        exchanges = ['binance', 'coinbase', 'kraken']
        for exchange in exchanges:
            try:
                client = self.exchange_manager.get_exchange_client(exchange)
                status = await client.test_connection()
                if status:
                    self.logger.info(f"Connected to {exchange}")
                else:
                    self.logger.warning(f"Failed to connect to {exchange}")
            except Exception as e:
                self.logger.error(f"Error connecting to {exchange}: {e}")
    
    async def run_backtesting(self):
        """Run comprehensive backtesting"""
        self.logger.info("Running comprehensive backtesting")
        
        # Define strategies
        strategy_configs = [
            # Add your strategy configurations here
        ]
        
        # Run backtests
        results = self.backtesting_framework.run_all_strategies_backtest(strategy_configs)
        
        # Generate report
        report = self.backtesting_framework.generate_comprehensive_report(results)
        
        # Store results
        self.performance_metrics = report['summary']
        
        self.logger.info(f"Backtesting completed: {len(results)} strategies tested")
    
    async def start_live_trading(self):
        """Start live trading with monitoring"""
        self.logger.info("Starting live trading")
        
        while True:
            try:
                # Monitor market conditions
                await self.monitor_market_conditions()
                
                # Check risk limits
                await self.check_risk_limits()
                
                # Execute trading strategies
                await self.execute_strategies()
                
                # Update performance metrics
                await self.update_performance_metrics()
                
                # Wait before next iteration
                await asyncio.sleep(1)
                
            except Exception as e:
                self.logger.error(f"Error in live trading: {e}")
                await asyncio.sleep(5)
    
    async def monitor_market_conditions(self):
        """Monitor market conditions and volatility"""
        # Get market data
        # Calculate volatility
        # Check for market events
        pass
    
    async def check_risk_limits(self):
        """Check risk limits and constraints"""
        # Check position sizes
        # Check drawdown limits
        # Check volatility limits
        pass
    
    async def execute_strategies(self):
        """Execute trading strategies"""
        # Generate signals
        # Place orders
        # Monitor positions
        pass
    
    async def update_performance_metrics(self):
        """Update performance metrics"""
        # Calculate current performance
        # Update risk metrics
        # Generate alerts if needed
        pass
    
    async def handle_error(self, error):
        """Handle system errors"""
        self.logger.error(f"System error: {error}")
        # Send alerts
        # Stop trading if necessary
        # Notify administrators
        pass

async def main():
    # Initialize production trading system
    trading_system = ProductionTradingSystem()
    
    # Run the system
    await trading_system.run_trading_system()

if __name__ == "__main__":
    asyncio.run(main())
```

---

## 📚 **Additional Examples**

### **Example 13: Risk Management System**

```python
"""
Risk Management System Example
This example demonstrates comprehensive risk management
with real-time monitoring and controls.
"""

import pandas as pd
import numpy as np
from src.infrastructure.mathematical_foundations import calculate_var_cvar, kelly_criterion
from src.infrastructure.logging_system import get_logger

class RiskManagementSystem:
    """Comprehensive risk management system"""
    
    def __init__(self):
        self.logger = get_logger("RiskManagementSystem")
        self.max_position_size = 0.1
        self.max_drawdown_limit = 0.2
        self.max_volatility_limit = 0.3
        self.var_limit_95 = 0.05
        self.var_limit_99 = 0.02
        
    def calculate_position_size(self, returns, win_rate, avg_win, avg_loss):
        """Calculate optimal position size using Kelly criterion"""
        try:
            # Calculate Kelly criterion
            kelly_fraction = kelly_criterion(
                win_rate * avg_win - (1 - win_rate) * avg_loss,
                win_rate * avg_win**2 + (1 - win_rate) * avg_loss**2
            )
            
            # Apply position size limits
            position_size = min(kelly_fraction, self.max_position_size)
            
            self.logger.info(f"Calculated position size: {position_size:.4f}")
            return position_size
            
        except Exception as e:
            self.logger.error(f"Error calculating position size: {e}")
            return 0.01  # Default conservative position size
    
    def check_risk_limits(self, portfolio_value, positions, returns):
        """Check risk limits and constraints"""
        risk_violations = []
        
        try:
            # Check position sizes
            for symbol, position in positions.items():
                position_size = abs(position) / portfolio_value
                if position_size > self.max_position_size:
                    risk_violations.append(f"Position size violation for {symbol}: {position_size:.2%}")
            
            # Check portfolio volatility
            portfolio_volatility = returns.std() * np.sqrt(252)
            if portfolio_volatility > self.max_volatility_limit:
                risk_violations.append(f"Volatility limit exceeded: {portfolio_volatility:.2%}")
            
            # Check VaR limits
            var_95, cvar_95 = calculate_var_cvar(returns, 0.05)
            if var_95 > self.var_limit_95:
                risk_violations.append(f"VaR 95% limit exceeded: {var_95:.2%}")
            
            # Check drawdown limits
            cumulative_returns = (1 + returns).cumprod()
            peak = cumulative_returns.expanding().max()
            drawdown = (cumulative_returns - peak) / peak
            max_drawdown = drawdown.min()
            
            if max_drawdown < -self.max_drawdown_limit:
                risk_violations.append(f"Drawdown limit exceeded: {max_drawdown:.2%}")
            
            # Log violations
            if risk_violations:
                for violation in risk_violations:
                    self.logger.warning(f"Risk violation: {violation}")
            else:
                self.logger.info("All risk limits within acceptable ranges")
            
            return risk_violations
            
        except Exception as e:
            self.logger.error(f"Error checking risk limits: {e}")
            return [f"Error checking risk limits: {e}"]

def main():
    # Initialize risk management system
    risk_system = RiskManagementSystem()
    
    # Example usage
    returns = pd.Series(np.random.normal(0.001, 0.02, 1000))
    positions = {'AAPL': 10000, 'MSFT': 15000, 'GOOGL': 8000}
    portfolio_value = 100000
    
    # Calculate position size
    position_size = risk_system.calculate_position_size(returns, 0.6, 0.05, 0.03)
    print(f"Optimal position size: {position_size:.4f}")
    
    # Check risk limits
    violations = risk_system.check_risk_limits(portfolio_value, positions, returns)
    print(f"Risk violations: {len(violations)}")
    for violation in violations:
        print(f"  - {violation}")

if __name__ == "__main__":
    main()
```

---

## 🎯 **Conclusion**

These examples demonstrate the comprehensive capabilities of the Ultimate Algorithmic Trading Encyclopedia. From basic strategies to advanced machine learning and production systems, you now have practical examples for every aspect of algorithmic trading.

**Key Takeaways:**
- Start with simple examples and gradually add complexity
- Always implement proper risk management
- Use comprehensive backtesting before live trading
- Monitor performance continuously
- Implement proper error handling and logging

**Next Steps:**
1. Run the basic examples to understand the framework
2. Modify parameters to test different scenarios
3. Implement your own strategies using the provided templates
4. Set up production systems with proper monitoring
5. Continuously improve and optimize your strategies

**Happy Trading!** 🚀

---

© 2025 | The Ultimate Algorithmic Trading Encyclopedia  
**Code Examples Version: 1.0.0**
