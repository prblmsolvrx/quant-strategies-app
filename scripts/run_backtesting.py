#!/usr/bin/env python3
"""
Backtesting launcher for The Ultimate Algorithmic Trading Encyclopedia
"""

import sys
import yaml
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def main():
    print("🧪 Running Comprehensive Backtesting Framework")
    print("=" * 50)
    
    try:
        from backtesting.comprehensive_backtesting_framework import ComprehensiveBacktestingFramework
        from backtesting.core.strategy_adapters import StrategyConfig
        
        # Load strategies configuration
        config_path = Path(__file__).parent.parent / "config" / "strategies.yaml"
        if not config_path.exists():
            print("❌ Error: strategies.yaml not found!")
            print("Please run 'python setup.py' first to set up the system.")
            return
        
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
        
        # Get enabled strategies
        enabled_strategies = [s for s in config['strategies'] if s.get('enabled', True)]
        
        if not enabled_strategies:
            print("❌ Error: No enabled strategies found!")
            return
        
        print(f"Found {len(enabled_strategies)} enabled strategies")
        
        # Convert to StrategyConfig objects
        strategy_configs = []
        for strategy in enabled_strategies[:5]:  # Limit to first 5 for demo
            config_obj = StrategyConfig(
                strategy_name=strategy['name'],
                strategy_type=strategy['type'],
                symbols=strategy['symbols'],
                parameters=strategy.get('parameters', {}),
                start_date=strategy.get('start_date', '2020-01-01'),
                end_date=strategy.get('end_date', '2023-12-31'),
                initial_capital=strategy.get('initial_capital', 100000),
                commission=strategy.get('commission', 0.001),
                slippage=strategy.get('slippage', 0.0005)
            )
            strategy_configs.append(config_obj)
        
        # Initialize and run backtesting
        framework = ComprehensiveBacktestingFramework()
        results = framework.run_all_strategies_backtest(strategy_configs)
        
        # Generate report
        report = framework.generate_comprehensive_report(results)
        
        print(f"✅ Backtesting completed for {len(results)} strategies")
        print(f"📊 Average Sharpe ratio: {report['summary']['average_sharpe_ratio']:.3f}")
        print(f"📈 Best strategy: {report['summary']['best_performing_strategy']}")
        print(f"📉 Worst strategy: {report['summary']['worst_performing_strategy']}")
        print(f"🎯 Success rate: {report['summary']['success_rate']:.2%}")
        
        # Print top 3 strategies
        print("\n=== TOP 3 STRATEGIES BY SHARPE RATIO ===")
        sorted_results = sorted(report['strategy_rankings']['by_sharpe_ratio'], 
                              key=lambda x: x[1], reverse=True)
        for i, (strategy, sharpe) in enumerate(sorted_results[:3]):
            print(f"{i+1}. {strategy}: {sharpe:.3f}")
        
        # Save results
        results_path = Path(__file__).parent.parent / "backtesting" / "results"
        results_path.mkdir(parents=True, exist_ok=True)
        
        import json
        with open(results_path / "latest_results.json", 'w') as f:
            json.dump(report, f, indent=2, default=str)
        
        print(f"\n📁 Results saved to: {results_path / 'latest_results.json'}")
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Please ensure all dependencies are installed: pip install -r requirements.txt")
    except Exception as e:
        print(f"❌ Error running backtesting: {e}")
        print("Please check your configuration and try again.")

if __name__ == "__main__":
    main()
