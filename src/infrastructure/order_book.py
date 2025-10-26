# Strategy implementation

The order book is the fundamental data structure that maintains all active buy and sell orders for a security. Understanding its mechanics is crucial for algorithmic trading success.

Complete Order Book Structure:

from dataclasses import dataclass
from typing import List, Dict, Optional
from decimal import Decimal
import heapq
from collections import defaultdict
import numpy as np
import pandas as pd
from datetime import datetime, timezone
import logging

@dataclass
class Order:
    """Represents a single order in the order book"""
    order_id: str
    symbol: str
    side: str  # 'buy' or 'sell'
    price: Decimal
    quantity: Decimal
    timestamp: datetime
    order_type: str = 'limit'  # 'limit', 'market', 'stop', 'stop_limit'
    time_in_force: str = 'GTC'  # 'GTC', 'IOC', 'FOK', 'DAY'
    client_id: Optional[str] = None
    
    def __post_init__(self):
        """Validate order parameters"""
        if self.side not in ['buy', 'sell']:
            raise ValueError("Side must be 'buy' or 'sell'")
        if self.price <= 0:
            raise ValueError("Price must be positive")
        if self.quantity <= 0:
            raise ValueError("Quantity must be positive")

class OrderBook:
    """
    Advanced Order Book Implementation with Microsecond Precision
    
    Features:
Priority queue for price-time priority
Real-time depth tracking
Trade matching engine
Market impact analysis
Latency optimization
    """
    
    def __init__(self, symbol: str, tick_size: Decimal = Decimal('0.01')):
        self.symbol = symbol
        self.tick_size = tick_size
        
        # Order storage - using heaps for O(log n) operations
        self.buy_orders = []  # Max heap (negative prices)
        self.sell_orders = []  # Min heap
        
        # Order lookup for O(1) access
        self.orders: Dict[str, Order] = {}
        
        # Price levels for depth analysis
        self.buy_levels: Dict[Decimal, Decimal] = defaultdict(Decimal)
        self.sell_levels: Dict[Decimal, Decimal] = defaultdict(Decimal)
        
        # Trade history
        self.trades: List[Dict] = []
        
        # Market data
        self.last_price: Optional[Decimal] = None
        self.last_trade_time: Optional[datetime] = None
        self.best_bid: Optional[Decimal] = None
        self.best_ask: Optional[Decimal] = None
        self.spread: Optional[Decimal] = None
        
        # Statistics
        self.total_volume: Decimal = Decimal('0')
        self.total_trades: int = 0
        self.vwap: Optional[Decimal] = None
        
        # Logging
        self.logger = logging.getLogger(f"OrderBook_{symbol}")
        
    def add_order(self, order: Order) -> List[Dict]:
        """
        Add order to the book and execute any matches
        
        Returns:
            List of trades executed
        """
        trades = []
        
        # Validate order
        if order.symbol != self.symbol:
            raise ValueError(f"Order symbol {order.symbol} doesn't match book symbol {self.symbol}")
        
        # Round price to tick size
        order.price = self._round_to_tick(order.price)
        
        # Store order
        self.orders[order.order_id] = order
        
        if order.side == 'buy':
            trades = self._process_buy_order(order)
        else:
            trades = self._process_sell_order(order)
        
        # Update market data
        self._update_market_data()
        
        return trades
    
    def _process_buy_order(self, order: Order) -> List[Dict]:
        """Process a buy order against existing sell orders"""
        trades = []
        remaining_qty = order.quantity
        
        # Try to match against existing sell orders
        while remaining_qty > 0 and self.sell_orders:
            # Get best sell order
            sell_order = heapq.heappop(self.sell_orders)[1]
            
            if sell_order.price > order.price:
                # No more matches possible
                heapq.heappush(self.sell_orders, (sell_order.price, sell_order))
                break
            
            # Execute trade
            trade_qty = min(remaining_qty, sell_order.quantity)
            trade_price = sell_order.price  # Price-time priority
            
            trade = {
                'trade_id': f"{order.order_id}_{sell_order.order_id}_{len(self.trades)}",
                'buyer_id': order.order_id,
                'seller_id': sell_order.order_id,
                'symbol': self.symbol,
                'price': float(trade_price),
                'quantity': float(trade_qty),
                'timestamp': datetime.now(timezone.utc),
                'side': 'buy'
            }
            
            trades.append(trade)
            self.trades.append(trade)
            
            # Update quantities
            remaining_qty -= trade_qty
            sell_order.quantity -= trade_qty
            
            # Update statistics
            self.total_volume += trade_qty
            self.total_trades += 1
            self.last_price = trade_price
            self.last_trade_time = trade['timestamp']
            
            # If sell order still has quantity, put it back
            if sell_order.quantity > 0:
                heapq.heappush(self.sell_orders, (sell_order.price, sell_order))
            else:
                # Remove completed order
                del self.orders[sell_order.order_id]
                self.sell_levels[sell_order.price] -= sell_order.quantity
        
        # If buy order still has quantity, add to book
        if remaining_qty > 0:
            order.quantity = remaining_qty
            heapq.heappush(self.buy_orders, (-order.price, order))  # Negative for max heap
            self.buy_levels[order.price] += remaining_qty
        
        return trades
    
    def _process_sell_order(self, order: Order) -> List[Dict]:
        """Process a sell order against existing buy orders"""
        trades = []
        remaining_qty = order.quantity
        
        # Try to match against existing buy orders
        while remaining_qty > 0 and self.buy_orders:
            # Get best buy order
            buy_order = heapq.heappop(self.buy_orders)[1]
            
            if buy_order.price < order.price:
                # No more matches possible
                heapq.heappush(self.buy_orders, (-buy_order.price, buy_order))
                break
            
            # Execute trade
            trade_qty = min(remaining_qty, buy_order.quantity)
            trade_price = buy_order.price  # Price-time priority
            
            trade = {
                'trade_id': f"{buy_order.order_id}_{order.order_id}_{len(self.trades)}",
                'buyer_id': buy_order.order_id,
                'seller_id': order.order_id,
                'symbol': self.symbol,
                'price': float(trade_price),
                'quantity': float(trade_qty),
                'timestamp': datetime.now(timezone.utc),
                'side': 'sell'
            }
            
            trades.append(trade)
            self.trades.append(trade)
            
            # Update quantities
            remaining_qty -= trade_qty
            buy_order.quantity -= trade_qty
            
            # Update statistics
            self.total_volume += trade_qty
            self.total_trades += 1
            self.last_price = trade_price
            self.last_trade_time = trade['timestamp']
            
            # If buy order still has quantity, put it back
            if buy_order.quantity > 0:
                heapq.heappush(self.buy_orders, (-buy_order.price, buy_order))
            else:
                # Remove completed order
                del self.orders[buy_order.order_id]
                self.buy_levels[buy_order.price] -= buy_order.quantity
        
        # If sell order still has quantity, add to book
        if remaining_qty > 0:
            order.quantity = remaining_qty
            heapq.heappush(self.sell_orders, (order.price, order))
            self.sell_levels[order.price] += remaining_qty
        
        return trades
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an existing order"""
        if order_id not in self.orders:
            return False
        
        order = self.orders[order_id]
        
        if order.side == 'buy':
            # Remove from buy heap
            self.buy_orders = [(p, o) for p, o in self.buy_orders if o.order_id != order_id]
            heapq.heapify(self.buy_orders)
            self.buy_levels[order.price] -= order.quantity
        else:
            # Remove from sell heap
            self.sell_orders = [(p, o) for p, o in self.sell_orders if o.order_id != order_id]
            heapq.heapify(self.sell_orders)
            self.sell_levels[order.price] -= order.quantity
        
        del self.orders[order_id]
        return True
    
    def modify_order(self, order_id: str, new_price: Optional[Decimal] = None, 
                    new_quantity: Optional[Decimal] = None) -> bool:
        """Modify an existing order"""
        if order_id not in self.orders:
            return False
        
        # Cancel and re-add with new parameters
        order = self.orders[order_id]
        self.cancel_order(order_id)
        
        if new_price is not None:
            order.price = new_price
        if new_quantity is not None:
            order.quantity = new_quantity
        
        self.add_order(order)
        return True
    
    def get_market_depth(self, levels: int = 10) -> Dict:
        """Get market depth for top N levels"""
        buy_depth = []
        sell_depth = []
        
        # Get top buy levels
        buy_prices = sorted(self.buy_levels.keys(), reverse=True)[:levels]
        for price in buy_prices:
            buy_depth.append({
                'price': float(price),
                'quantity': float(self.buy_levels[price])
            })
        
        # Get top sell levels
        sell_prices = sorted(self.sell_levels.keys())[:levels]
        for price in sell_prices:
            sell_depth.append({
                'price': float(price),
                'quantity': float(self.sell_levels[price])
            })
        
        return {
            'symbol': self.symbol,
            'timestamp': datetime.now(timezone.utc),
            'buy_depth': buy_depth,
            'sell_depth': sell_depth,
            'best_bid': float(self.best_bid) if self.best_bid else None,
            'best_ask': float(self.best_ask) if self.best_ask else None,
            'spread': float(self.spread) if self.spread else None,
            'last_price': float(self.last_price) if self.last_price else None
        }
    
    def get_order_book_snapshot(self) -> Dict:
        """Get complete order book snapshot"""
        return {
            'symbol': self.symbol,
            'timestamp': datetime.now(timezone.utc),
            'bids': [(float(p), float(q)) for p, q in sorted(self.buy_levels.items(), reverse=True)],
            'asks': [(float(p), float(q)) for p, q in sorted(self.sell_levels.items())],
            'last_price': float(self.last_price) if self.last_price else None,
            'total_volume': float(self.total_volume),
            'total_trades': self.total_trades,
            'vwap': float(self.vwap) if self.vwap else None
        }
    
    def calculate_vwap(self, period_minutes: int = 60) -> Decimal:
        """Calculate Volume Weighted Average Price"""
        if not self.trades:
            return Decimal('0')
        
        cutoff_time = datetime.now(timezone.utc) - timedelta(minutes=period_minutes)
        recent_trades = [t for t in self.trades if t['timestamp'] >= cutoff_time]
        
        if not recent_trades:
            return Decimal('0')
        
        total_value = sum(t['price'] * t['quantity'] for t in recent_trades)
        total_volume = sum(t['quantity'] for t in recent_trades)
        
        return Decimal(str(total_value / total_volume)) if total_volume > 0 else Decimal('0')
    
    def calculate_market_impact(self, order_size: Decimal) -> Dict:
        """
        Calculate expected market impact for a given order size
        
        Uses Kyle's Lambda model and empirical analysis
        """
        if not self.trades or not self.buy_levels or not self.sell_levels:
            return {'impact': 0, 'confidence': 0}
        
        # Calculate Kyle's Lambda (price impact coefficient)
        price_changes = []
        volume_changes = []
        
        for i in range(1, len(self.trades)):
            price_change = self.trades[i]['price'] - self.trades[i-1]['price']
            volume = self.trades[i]['quantity']
            price_changes.append(price_change)
            volume_changes.append(volume)
        
        if len(price_changes) < 2:
            return {'impact': 0, 'confidence': 0}
        
        # Simple linear regression for lambda
        lambda_coeff = np.corrcoef(volume_changes, price_changes)[0, 1] if len(price_changes) > 1 else 0
        
        # Calculate expected impact
        expected_impact = lambda_coeff * float(order_size)
        
        # Calculate confidence based on R-squared
        confidence = abs(lambda_coeff)  2 if lambda_coeff != 0 else 0
        
        return {
            'impact': expected_impact,
            'confidence': confidence,
            'lambda': lambda_coeff,
            'order_size': float(order_size)
        }
    
    def _round_to_tick(self, price: Decimal) -> Decimal:
        """Round price to nearest tick size"""
        return (price / self.tick_size).quantize(Decimal('1')) * self.tick_size
    
    def _update_market_data(self):
        """Update market data after order book changes"""
        # Update best bid/ask
        if self.buy_levels:
            self.best_bid = max(self.buy_levels.keys())
        else:
            self.best_bid = None
        
        if self.sell_levels:
            self.best_ask = min(self.sell_levels.keys())
        else:
            self.best_ask = None
        
        # Update spread
        if self.best_bid and self.best_ask:
            self.spread = self.best_ask - self.best_bid
        else:
            self.spread = None
        
        # Update VWAP
        self.vwap = self.calculate_vwap()
    
    def get_statistics(self) -> Dict:
        """Get comprehensive order book statistics"""
        return {
            'symbol': self.symbol,
            'total_orders': len(self.orders),
            'total_trades': self.total_trades,
            'total_volume': float(self.total_volume),
            'last_price': float(self.last_price) if self.last_price else None,
            'best_bid': float(self.best_bid) if self.best_bid else None,
            'best_ask': float(self.best_ask) if self.best_ask else None,
            'spread': float(self.spread) if self.spread else None,
            'vwap': float(self.vwap) if self.vwap else None,
            'buy_levels': len(self.buy_levels),
            'sell_levels': len(self.sell_levels),
            'timestamp': datetime.now(timezone.utc)
        }



class MarketMicrostructureAnalyzer:
    """
    Advanced market microstructure analysis tools
    
    Features:
Order flow imbalance analysis
Trade classification (buyer/seller initiated)
Market impact modeling
Liquidity analysis
Price discovery metrics
    """
    
    def __init__(self, order_book: OrderBook):
        self.order_book = order_book
        self.trade_classifications = []
        self.order_flow_imbalance = []
        
    def classify_trades(self) -> List[Dict]:
        """
        Classify trades as buyer-initiated or seller-initiated
        
        Uses Lee-Ready algorithm and tick rule
        """
        classifications = []
        
        for i, trade in enumerate(self.order_book.trades):
            classification = self._classify_single_trade(trade, i)
            classifications.append(classification)
        
        self.trade_classifications = classifications
        return classifications
    
    def _classify_single_trade(self, trade: Dict, index: int) -> Dict:
        """Classify a single trade using multiple methods"""
        classification = {
            'trade_id': trade['trade_id'],
            'timestamp': trade['timestamp'],
            'price': trade['price'],
            'quantity': trade['quantity']
        }
        
        # Method 1: Tick Rule
        if index == 0:
            # First trade - use midpoint
            midpoint = (self.order_book.best_bid + self.order_book.best_ask) / 2
            classification['tick_rule'] = 'buy' if trade['price'] >= midpoint else 'sell'
        else:
            prev_trade = self.order_book.trades[index - 1]
            if trade['price'] > prev_trade['price']:
                classification['tick_rule'] = 'buy'
            elif trade['price'] < prev_trade['price']:
                classification['tick_rule'] = 'sell'
            else:
                # Same price - use previous classification
                classification['tick_rule'] = classifications[index - 1]['tick_rule']
        
        # Method 2: Quote Rule (Lee-Ready)
        if self.order_book.best_bid and self.order_book.best_ask:
            if trade['price'] >= self.order_book.best_ask:
                classification['quote_rule'] = 'buy'
            elif trade['price'] <= self.order_book.best_bid:
                classification['quote_rule'] = 'sell'
            else:
                # Trade within spread - use tick rule
                classification['quote_rule'] = classification['tick_rule']
        else:
            classification['quote_rule'] = classification['tick_rule']
        
        # Final classification (prefer quote rule)
        classification['final'] = classification['quote_rule']
        
        return classification
    
    def calculate_order_flow_imbalance(self, window_minutes: int = 5) -> List[Dict]:
        """
        Calculate order flow imbalance over time windows
        
        OFI = Σ(V_buy - V_sell) / Σ(V_buy + V_sell)
        """
        if not self.trade_classifications:
            self.classify_trades()
        
        imbalances = []
        window_size = timedelta(minutes=window_minutes)
        
        # Group trades by time windows
        trade_groups = defaultdict(list)
        for trade in self.trade_classifications:
            window_start = trade['timestamp'].replace(
                minute=trade['timestamp'].minute // window_minutes * window_minutes,
                second=0,
                microsecond=0
            )
            trade_groups[window_start].append(trade)
        
        # Calculate imbalance for each window
        for window_start, trades in trade_groups.items():
            buy_volume = sum(t['quantity'] for t in trades if t['final'] == 'buy')
            sell_volume = sum(t['quantity'] for t in trades if t['final'] == 'sell')
            total_volume = buy_volume + sell_volume
            
            imbalance = (buy_volume - sell_volume) / total_volume if total_volume > 0 else 0
            
            imbalances.append({
                'window_start': window_start,
                'window_end': window_start + window_size,
                'buy_volume': buy_volume,
                'sell_volume': sell_volume,
                'total_volume': total_volume,
                'imbalance': imbalance,
                'trade_count': len(trades)
            })
        
        self.order_flow_imbalance = imbalances
        return imbalances
    
    def calculate_vpin(self, volume_buckets: int = 50) -> List[Dict]:
        """
        Calculate Volume-Synchronized Probability of Informed Trading (VPIN)
        
        VPIN = Σ / Σ(V_buy + V_sell)
        """
        if not self.trade_classifications:
            self.classify_trades()
        
        # Calculate volume per bucket
        total_volume = sum(t['quantity'] for t in self.trade_classifications)
        bucket_size = total_volume / volume_buckets
        
        vpin_values = []
        current_bucket = 0
        bucket_buy_volume = 0
        bucket_sell_volume = 0
        
        for trade in self.trade_classifications:
            bucket_buy_volume += trade['quantity'] if trade['final'] == 'buy' else 0
            bucket_sell_volume += trade['quantity'] if trade['final'] == 'sell' else 0
            
            # Check if bucket is full
            if bucket_buy_volume + bucket_sell_volume >= bucket_size:
                vpin = abs(bucket_buy_volume - bucket_sell_volume) / bucket_size
                
                vpin_values.append({
                    'bucket': current_bucket,
                    'vpin': vpin,
                    'buy_volume': bucket_buy_volume,
                    'sell_volume': bucket_sell_volume,
                    'timestamp': trade['timestamp']
                })
                
                # Reset bucket
                current_bucket += 1
                bucket_buy_volume = 0
                bucket_sell_volume = 0
        
        return vpin_values
    
    def calculate_kyle_lambda(self) -> Dict:
        """
        Calculate Kyle's Lambda (price impact coefficient)
        
        λ = Cov(ΔP, V) / Var(V)
        """
        if len(self.trade_classifications) < 2:
            return {'lambda': 0, 'confidence': 0, 'r_squared': 0}
        
        # Calculate price changes and volumes
        price_changes = []
        volumes = []
        
        for i in range(1, len(self.trade_classifications)):
            price_change = (self.trade_classifications[i]['price'] - 
                          self.trade_classifications[i-1]['price'])
            volume = self.trade_classifications[i]['quantity']
            
            price_changes.append(price_change)
            volumes.append(volume)
        
        if len(price_changes) < 2:
            return {'lambda': 0, 'confidence': 0, 'r_squared': 0}
        
        # Calculate Kyle's Lambda
        price_changes = np.array(price_changes)
        volumes = np.array(volumes)
        
        covariance = np.cov(volumes, price_changes)[0, 1]
        volume_variance = np.var(volumes)
        
        kyle_lambda = covariance / volume_variance if volume_variance > 0 else 0
        
        # Calculate R-squared for confidence
        if len(price_changes) > 1:
            correlation = np.corrcoef(volumes, price_changes)[0, 1]
            r_squared = correlation  2
        else:
            r_squared = 0
        
        return {
            'lambda': kyle_lambda,
            'confidence': r_squared,
            'r_squared': r_squared,
            'covariance': covariance,
            'volume_variance': volume_variance,
            'sample_size': len(price_changes)
        }
    
    def analyze_liquidity(self) -> Dict:
        """
        Comprehensive liquidity analysis
        
        Metrics:
Bid-ask spread
Market depth
Price impact
Liquidity provision
        """
        if not self.order_book.buy_levels or not self.order_book.sell_levels:
            return {'error': 'Insufficient data for liquidity analysis'}
        
        # Calculate spread metrics
        spreads = []
        for trade in self.order_book.trades:
            if self.order_book.best_bid and self.order_book.best_ask:
                spread = self.order_book.best_ask - self.order_book.best_bid
                spreads.append(float(spread))
        
        avg_spread = np.mean(spreads) if spreads else 0
        median_spread = np.median(spreads) if spreads else 0
        
        # Calculate market depth
        total_bid_depth = sum(self.order_book.buy_levels.values())
        total_ask_depth = sum(self.order_book.sell_levels.values())
        
        # Calculate price impact
        kyle_lambda = self.calculate_kyle_lambda()
        
        # Calculate liquidity provision ratio
        liquidity_provision = min(total_bid_depth, total_ask_depth) / max(total_bid_depth, total_ask_depth)
        
        return {
            'average_spread': avg_spread,
            'median_spread': median_spread,
            'spread_volatility': np.std(spreads) if spreads else 0,
            'total_bid_depth': float(total_bid_depth),
            'total_ask_depth': float(total_ask_depth),
            'depth_imbalance': (total_bid_depth - total_ask_depth) / (total_bid_depth + total_ask_depth),
            'liquidity_provision_ratio': liquidity_provision,
            'kyle_lambda': kyle_lambda['lambda'],
            'price_impact_confidence': kyle_lambda['confidence'],
            'analysis_timestamp': datetime.now(timezone.utc)
        }



def test_order_book():
    """Test the order book implementation"""
    # Create order book
    book = OrderBook("AAPL", Decimal('0.01'))
    
    # Add some orders
    orders = [
        Order("1", "AAPL", "buy", Decimal('150.00'), Decimal('100'), datetime.now()),
        Order("2", "AAPL", "buy", Decimal('149.99'), Decimal('200'), datetime.now()),
        Order("3", "AAPL", "sell", Decimal('150.01'), Decimal('150'), datetime.now()),
        Order("4", "AAPL", "sell", Decimal('150.02'), Decimal('100'), datetime.now()),
    ]
    
    # Process orders
    for order in orders:
        trades = book.add_order(order)
        print(f"Added order {order.order_id}: {trades}")
    
    # Get market depth
    depth = book.get_market_depth(5)
    print(f"Market Depth: {depth}")
    
    # Get statistics
    stats = book.get_statistics()
    print(f"Order Book Statistics: {stats}")
    
    # Test market impact
    impact = book.calculate_market_impact(Decimal('1000'))
    print(f"Market Impact for 1000 shares: {impact}")

if __name__ == "__main__":
    test_order_book()
