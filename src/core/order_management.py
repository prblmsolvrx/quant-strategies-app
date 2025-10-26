# Strategy implementation

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Optional, Callable
from decimal import Decimal
from datetime import datetime, timezone, timedelta
from enum import Enum
import asyncio
import logging
from collections import defaultdict
import numpy as np

class OrderStatus(Enum):
    """Order status enumeration"""
    PENDING = "pending"
    SUBMITTED = "submitted"
    PARTIALLY_FILLED = "partially_filled"
    FILLED = "filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    EXPIRED = "expired"

class OrderSide(Enum):
    """Order side enumeration"""
    BUY = "buy"
    SELL = "sell"

class OrderType(Enum):
    """Order type enumeration"""
    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"
    TRAILING_STOP = "trailing_stop"
    ICEBERG = "iceberg"
    TWAP = "twap"
    VWAP = "vwap"
    POV = "pov"  # Percentage of Volume
    IMPLEMENTATION_SHORTFALL = "implementation_shortfall"

class TimeInForce(Enum):
    """Time in force enumeration"""
    DAY = "day"
    GTC = "gtc"  # Good Till Cancelled
    IOC = "ioc"  # Immediate or Cancel
    FOK = "fok"  # Fill or Kill
    GTX = "gtx"  # Good Till Crossing
    GTD = "gtd"  # Good Till Date

@dataclass
class Order:
    """Base order class with all standard fields"""
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: Decimal
    price: Optional[Decimal] = None
    stop_price: Optional[Decimal] = None
    time_in_force: TimeInForce = TimeInForce.DAY
    client_order_id: Optional[str] = None
    timestamp: datetime = None
    status: OrderStatus = OrderStatus.PENDING
    
    # Advanced fields
    min_quantity: Optional[Decimal] = None
    max_quantity: Optional[Decimal] = None
    display_quantity: Optional[Decimal] = None  # For iceberg orders
    trailing_distance: Optional[Decimal] = None  # For trailing stops
    trailing_percentage: Optional[Decimal] = None
    
    # Execution parameters
    urgency: str = "normal"  # low, normal, high, urgent
    participation_rate: Optional[Decimal] = None  # For POV orders
    max_participation_rate: Optional[Decimal] = None
    
    # Risk management
    max_position_size: Optional[Decimal] = None
    stop_loss: Optional[Decimal] = None
    take_profit: Optional[Decimal] = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now(timezone.utc)

class AdvancedOrder(Order):
    """Advanced order with additional execution logic"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.execution_algorithm: Optional[str] = None
        self.execution_parameters: Dict = {}
        self.parent_order_id: Optional[str] = None
        self.child_orders: List[str] = []
        self.execution_history: List[Dict] = []
        self.filled_quantity: Decimal = Decimal('0')
        self.remaining_quantity: Decimal = self.quantity
        self.average_price: Optional[Decimal] = None
        self.commission: Decimal = Decimal('0')
        self.slippage: Decimal = Decimal('0')

class IcebergOrder(AdvancedOrder):
    """Iceberg order implementation"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.order_type = OrderType.ICEBERG
        self.display_quantity = kwargs.get('display_quantity', self.quantity * Decimal('0.1'))
        self.reveal_quantity = self.display_quantity
        self.hidden_quantity = self.quantity - self.display_quantity
        
    def should_reveal_more(self) -> bool:
        """Check if more quantity should be revealed"""
        return self.hidden_quantity > 0 and self.filled_quantity > 0
    
    def reveal_next_chunk(self) -> Decimal:
        """Reveal next chunk of hidden quantity"""
        if not self.should_reveal_more():
            return Decimal('0')
        
        reveal_amount = min(self.reveal_quantity, self.hidden_quantity)
        self.hidden_quantity -= reveal_amount
        return reveal_amount

class TWAPOrder(AdvancedOrder):
    """Time-Weighted Average Price order"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.order_type = OrderType.TWAP
        self.start_time = kwargs.get('start_time', datetime.now(timezone.utc))
        self.end_time = kwargs.get('end_time', self.start_time + timedelta(hours=1))
        self.time_slices = kwargs.get('time_slices', 60)  # Number of slices
        self.slice_duration = (self.end_time - self.start_time) / self.time_slices
        self.current_slice = 0
        self.slice_quantity = self.quantity / self.time_slices
        
    def get_current_slice_quantity(self) -> Decimal:
        """Get quantity for current time slice"""
        if datetime.now(timezone.utc) >= self.end_time:
            return self.remaining_quantity
        
        return min(self.slice_quantity, self.remaining_quantity)
    
    def should_submit_slice(self) -> bool:
        """Check if a new slice should be submitted"""
        current_time = datetime.now(timezone.utc)
        slice_start = self.start_time + timedelta(seconds=self.current_slice * self.slice_duration.total_seconds())
        return current_time >= slice_start and self.remaining_quantity > 0

class VWAPOrder(AdvancedOrder):
    """Volume-Weighted Average Price order"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.order_type = OrderType.VWAP
        self.start_time = kwargs.get('start_time', datetime.now(timezone.utc))
        self.end_time = kwargs.get('end_time', self.start_time + timedelta(hours=1))
        self.target_vwap = kwargs.get('target_vwap', None)
        self.max_deviation = kwargs.get('max_deviation', Decimal('0.01'))  # 1% max deviation
        self.volume_profile: List[Dict] = []
        self.current_vwap: Optional[Decimal] = None
        
    def update_volume_profile(self, timestamp: datetime, volume: Decimal, price: Decimal):
        """Update volume profile for VWAP calculation"""
        self.volume_profile.append({
            'timestamp': timestamp,
            'volume': volume,
            'price': price
        })
        
        # Calculate current VWAP
        if self.volume_profile:
            total_value = sum(v['volume'] * v['price'] for v in self.volume_profile)
            total_volume = sum(v['volume'] for v in self.volume_profile)
            self.current_vwap = total_value / total_volume if total_volume > 0 else None
    
    def get_target_quantity(self, market_volume: Decimal) -> Decimal:
        """Calculate target quantity based on market volume"""
        if not self.volume_profile:
            return self.remaining_quantity
        
        # Calculate participation rate based on historical volume
        avg_volume = sum(v['volume'] for v in self.volume_profile) / len(self.volume_profile)
        participation_rate = min(Decimal('0.1'), self.remaining_quantity / (avg_volume * Decimal('0.1')))
        
        return min(self.remaining_quantity, market_volume * participation_rate)

class POVOrder(AdvancedOrder):
    """Percentage of Volume order"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.order_type = OrderType.POV
        self.participation_rate = kwargs.get('participation_rate', Decimal('0.1'))  # 10%
        self.max_participation_rate = kwargs.get('max_participation_rate', Decimal('0.2'))  # 20%
        self.volume_window_minutes = kwargs.get('volume_window_minutes', 5)
        self.recent_volume: List[Dict] = []
        
    def update_volume_data(self, timestamp: datetime, volume: Decimal):
        """Update recent volume data"""
        self.recent_volume.append({
            'timestamp': timestamp,
            'volume': volume
        })
        
        # Keep only recent data
        cutoff_time = timestamp - timedelta(minutes=self.volume_window_minutes)
        self.recent_volume = [v for v in self.recent_volume if v['timestamp'] >= cutoff_time]
    
    def get_target_quantity(self, current_volume: Decimal) -> Decimal:
        """Calculate target quantity based on participation rate"""
        if not self.recent_volume:
            return self.remaining_quantity
        
        # Calculate average volume
        avg_volume = sum(v['volume'] for v in self.recent_volume) / len(self.recent_volume)
        
        # Calculate target quantity
        target_quantity = avg_volume * self.participation_rate
        
        # Apply max participation rate
        max_quantity = avg_volume * self.max_participation_rate
        target_quantity = min(target_quantity, max_quantity)
        
        return min(target_quantity, self.remaining_quantity)

class ImplementationShortfallOrder(AdvancedOrder):
    """Implementation Shortfall order (Almgren-Chriss model)"""
    
    def __init__(self, args, *kwargs):
        super().__init__(args, *kwargs)
        self.order_type = OrderType.IMPLEMENTATION_SHORTFALL
        self.risk_aversion = kwargs.get('risk_aversion', Decimal('0.1'))
        self.volatility = kwargs.get('volatility', Decimal('0.2'))
        self.liquidity_parameter = kwargs.get('liquidity_parameter', Decimal('0.001'))
        self.start_time = kwargs.get('start_time', datetime.now(timezone.utc))
        self.end_time = kwargs.get('end_time', self.start_time + timedelta(hours=1))
        self.optimal_schedule: List[Dict] = []
        
    def calculate_optimal_schedule(self):
        """Calculate optimal execution schedule using Almgren-Chriss model"""
        T = (self.end_time - self.start_time).total_seconds() / 3600  # Hours
        N = 60  # Number of time steps
        dt = T / N
        
        # Almgren-Chriss parameters
        sigma = self.volatility  # Volatility
        gamma = self.risk_aversion  # Risk aversion
        eta = self.liquidity_parameter  # Liquidity parameter
        
        # Calculate optimal trading rate
        tau = np.sqrt(gamma * sigma**2 / eta)
        
        # Generate schedule
        times = np.linspace(0, T, N)
        quantities = []
        
        for t in times:
            # Optimal quantity at time t
            q_t = self.quantity * np.sinh(tau * (T - t)) / np.sinh(tau * T)
            quantities.append(q_t)
        
        # Convert to schedule
        self.optimal_schedule = []
        for i, (t, q) in enumerate(zip(times, quantities)):
            if i == 0:
                trade_qty = self.quantity - q
            else:
                trade_qty = quantities[i-1] - q
            
            if trade_qty > 0:
                self.optimal_schedule.append({
                    'time_offset': t * 3600,  # Convert to seconds
                    'quantity': Decimal(str(trade_qty)),
                    'timestamp': self.start_time + timedelta(seconds=t * 3600)
                })
    
    def get_current_target_quantity(self) -> Decimal:
        """Get target quantity for current time"""
        current_time = datetime.now(timezone.utc)
        
        for schedule_item in self.optimal_schedule:
            if current_time >= schedule_item['timestamp']:
                return schedule_item['quantity']
        
        return Decimal('0')

class OrderManager:
    """Advanced order management system"""
    
    def __init__(self):
        self.orders: Dict[str, AdvancedOrder] = {}
        self.order_history: List[Dict] = []
        self.execution_algorithms: Dict[str, Callable] = {}
        self.risk_limits: Dict[str, Decimal] = {}
        self.logger = logging.getLogger("OrderManager")
        
        # Register execution algorithms
        self._register_execution_algorithms()
    
    def _register_execution_algorithms(self):
        """Register execution algorithms"""
        self.execution_algorithms = {
            'twap': self._execute_twap,
            'vwap': self._execute_vwap,
            'pov': self._execute_pov,
            'implementation_shortfall': self._execute_implementation_shortfall,
            'iceberg': self._execute_iceberg
        }
    
    def submit_order(self, order: AdvancedOrder) -> bool:
        """Submit an order for execution"""
        try:
            # Validate order
            if not self._validate_order(order):
                return False
            
            # Check risk limits
            if not self._check_risk_limits(order):
                return False
            
            # Store order
            self.orders[order.order_id] = order
            order.status = OrderStatus.SUBMITTED
            
            # Log order submission
            self._log_order_event(order, "submitted")
            
            # Start execution if algorithm is specified
            if order.execution_algorithm:
                asyncio.create_task(self._execute_order(order))
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error submitting order {order.order_id}: {e}")
            order.status = OrderStatus.REJECTED
            return False
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        if order_id not in self.orders:
            return False
        
        order = self.orders[order_id]
        order.status = OrderStatus.CANCELLED
        
        self._log_order_event(order, "cancelled")
        return True
    
    def modify_order(self, order_id: str, kwargs) -> bool:
        """Modify an existing order"""
        if order_id not in self.orders:
            return False
        
        order = self.orders[order_id]
        
        # Update order fields
        for key, value in kwargs.items():
            if hasattr(order, key):
                setattr(order, key, value)
        
        self._log_order_event(order, "modified")
        return True
    
    def get_order_status(self, order_id: str) -> Optional[Dict]:
        """Get order status"""
        if order_id not in self.orders:
            return None
        
        order = self.orders[order_id]
        return {
            'order_id': order.order_id,
            'status': order.status.value,
            'filled_quantity': float(order.filled_quantity),
            'remaining_quantity': float(order.remaining_quantity),
            'average_price': float(order.average_price) if order.average_price else None,
            'commission': float(order.commission),
            'slippage': float(order.slippage)
        }
    
    def get_all_orders(self) -> List[Dict]:
        """Get all orders"""
        return [self.get_order_status(order_id) for order_id in self.orders.keys()]
    
    async def _execute_order(self, order: AdvancedOrder):
        """Execute order using specified algorithm"""
        try:
            algorithm = self.execution_algorithms.get(order.execution_algorithm)
            if algorithm:
                await algorithm(order)
            else:
                self.logger.warning(f"Unknown execution algorithm: {order.execution_algorithm}")
                
        except Exception as e:
            self.logger.error(f"Error executing order {order.order_id}: {e}")
            order.status = OrderStatus.REJECTED
    
    async def _execute_twap(self, order: TWAPOrder):
        """Execute TWAP order"""
        while order.status == OrderStatus.SUBMITTED and order.remaining_quantity > 0:
            if order.should_submit_slice():
                slice_qty = order.get_current_slice_quantity()
                if slice_qty > 0:
                    # Submit slice order
                    await self._submit_slice_order(order, slice_qty)
                    order.current_slice += 1
            
            await asyncio.sleep(1)  # Check every second
    
    async def _execute_vwap(self, order: VWAPOrder):
        """Execute VWAP order"""
        while order.status == OrderStatus.SUBMITTED and order.remaining_quantity > 0:
            # Get market data and update volume profile
            market_data = await self._get_market_data(order.symbol)
            if market_data:
                order.update_volume_profile(
                    market_data['timestamp'],
                    market_data['volume'],
                    market_data['price']
                )
                
                # Calculate target quantity
                target_qty = order.get_target_quantity(market_data['volume'])
                if target_qty > 0:
                    await self._submit_slice_order(order, target_qty)
            
            await asyncio.sleep(1)
    
    async def _execute_pov(self, order: POVOrder):
        """Execute POV order"""
        while order.status == OrderStatus.SUBMITTED and order.remaining_quantity > 0:
            # Get market data
            market_data = await self._get_market_data(order.symbol)
            if market_data:
                order.update_volume_data(market_data['timestamp'], market_data['volume'])
                
                # Calculate target quantity
                target_qty = order.get_target_quantity(market_data['volume'])
                if target_qty > 0:
                    await self._submit_slice_order(order, target_qty)
            
            await asyncio.sleep(1)
    
    async def _execute_implementation_shortfall(self, order: ImplementationShortfallOrder):
        """Execute Implementation Shortfall order"""
        if not order.optimal_schedule:
            order.calculate_optimal_schedule()
        
        while order.status == OrderStatus.SUBMITTED and order.remaining_quantity > 0:
            target_qty = order.get_current_target_quantity()
            if target_qty > 0:
                await self._submit_slice_order(order, target_qty)
            
            await asyncio.sleep(1)
    
    async def _execute_iceberg(self, order: IcebergOrder):
        """Execute Iceberg order"""
        while order.status == OrderStatus.SUBMITTED and order.remaining_quantity > 0:
            if order.should_reveal_more():
                reveal_qty = order.reveal_next_chunk()
                if reveal_qty > 0:
                    await self._submit_slice_order(order, reveal_qty)
            
            await asyncio.sleep(1)
    
    async def _submit_slice_order(self, parent_order: AdvancedOrder, quantity: Decimal):
        """Submit a slice order"""
        slice_order = AdvancedOrder(
            order_id=f"{parent_order.order_id}_slice_{len(parent_order.child_orders)}",
            symbol=parent_order.symbol,
            side=parent_order.side,
            order_type=OrderType.LIMIT,
            quantity=quantity,
            price=parent_order.price,
            parent_order_id=parent_order.order_id
        )
        
        parent_order.child_orders.append(slice_order.order_id)
        
        # Simulate order execution
        await self._simulate_execution(slice_order)
        
        # Update parent order
        parent_order.filled_quantity += slice_order.filled_quantity
        parent_order.remaining_quantity -= slice_order.filled_quantity
        parent_order.commission += slice_order.commission
        parent_order.slippage += slice_order.slippage
        
        # Update average price
        if slice_order.filled_quantity > 0:
            if parent_order.average_price is None:
                parent_order.average_price = slice_order.average_price
            else:
                total_value = (parent_order.average_price * parent_order.filled_quantity + 
                              slice_order.average_price * slice_order.filled_quantity)
                parent_order.average_price = total_value / (parent_order.filled_quantity + slice_order.filled_quantity)
        
        # Check if order is complete
        if parent_order.remaining_quantity <= 0:
            parent_order.status = OrderStatus.FILLED
        
        self._log_order_event(parent_order, "slice_executed", {
            'slice_order_id': slice_order.order_id,
            'slice_quantity': float(slice_order.filled_quantity),
            'slice_price': float(slice_order.average_price) if slice_order.average_price else None
        })
    
    async def _simulate_execution(self, order: AdvancedOrder):
        """Simulate order execution"""
        # Simulate market conditions
        market_price = await self._get_market_price(order.symbol)
        
        if order.order_type == OrderType.MARKET:
            order.filled_quantity = order.quantity
            order.average_price = market_price
        elif order.order_type == OrderType.LIMIT:
            if order.side == OrderSide.BUY and order.price >= market_price:
                order.filled_quantity = order.quantity
                order.average_price = min(order.price, market_price)
            elif order.side == OrderSide.SELL and order.price <= market_price:
                order.filled_quantity = order.quantity
                order.average_price = max(order.price, market_price)
        
        # Calculate commission and slippage
        order.commission = order.filled_quantity * Decimal('0.001')  # 0.1% commission
        order.slippage = abs(order.average_price - market_price) if order.average_price else Decimal('0')
        
        order.remaining_quantity = order.quantity - order.filled_quantity
        
        if order.filled_quantity > 0:
            order.status = OrderStatus.FILLED if order.remaining_quantity == 0 else OrderStatus.PARTIALLY_FILLED
    
    async def _get_market_data(self, symbol: str) -> Optional[Dict]:
        """Get market data for symbol"""
        # This would connect to a real market data feed
        # For now, return simulated data
        return {
            'symbol': symbol,
            'timestamp': datetime.now(timezone.utc),
            'price': Decimal('150.00'),
            'volume': Decimal('1000'),
            'bid': Decimal('149.99'),
            'ask': Decimal('150.01')
        }
    
    async def _get_market_price(self, symbol: str) -> Decimal:
        """Get current market price"""
        market_data = await self._get_market_data(symbol)
        return market_data['price'] if market_data else Decimal('150.00')
    
    def _validate_order(self, order: AdvancedOrder) -> bool:
        """Validate order parameters"""
        if order.quantity <= 0:
            self.logger.error(f"Invalid quantity: {order.quantity}")
            return False
        
        if order.order_type == OrderType.LIMIT and order.price is None:
            self.logger.error("Limit order must have price")
            return False
        
        if order.order_type in [OrderType.STOP, OrderType.STOP_LIMIT] and order.stop_price is None:
            self.logger.error("Stop order must have stop price")
            return False
        
        return True
    
    def _check_risk_limits(self, order: AdvancedOrder) -> bool:
        """Check risk limits"""
        # Check position limits
        if order.max_position_size:
            current_position = self._get_current_position(order.symbol)
            if current_position + order.quantity > order.max_position_size:
                self.logger.error(f"Order would exceed position limit")
                return False
        
        return True
    
    def _get_current_position(self, symbol: str) -> Decimal:
        """Get current position for symbol"""
        # This would query the position database
        return Decimal('0')
    
    def _log_order_event(self, order: AdvancedOrder, event: str, data: Dict = None):
        """Log order event"""
        log_entry = {
            'timestamp': datetime.now(timezone.utc),
            'order_id': order.order_id,
            'event': event,
            'data': data or {}
        }
        
        self.order_history.append(log_entry)
        self.logger.info(f"Order {order.order_id}: {event}")



async def test_order_manager():
    """Test the order management system"""
    manager = OrderManager()
    
    # Create TWAP order
    twap_order = TWAPOrder(
        order_id="TWAP_001",
        symbol="AAPL",
        side=OrderSide.BUY,
        order_type=OrderType.TWAP,
        quantity=Decimal('1000'),
        price=Decimal('150.00'),
        start_time=datetime.now(timezone.utc),
        end_time=datetime.now(timezone.utc) + timedelta(minutes=10),
        time_slices=10
    )
    twap_order.execution_algorithm = 'twap'
    
    # Submit order
    success = manager.submit_order(twap_order)
    print(f"TWAP Order submitted: {success}")
    
    # Create VWAP order
    vwap_order = VWAPOrder(
        order_id="VWAP_001",
        symbol="AAPL",
        side=OrderSide.SELL,
        order_type=OrderType.VWAP,
        quantity=Decimal('500'),
        price=Decimal('151.00'),
        start_time=datetime.now(timezone.utc),
        end_time=datetime.now(timezone.utc) + timedelta(minutes=5)
    )
    vwap_order.execution_algorithm = 'vwap'
    
    # Submit order
    success = manager.submit_order(vwap_order)
    print(f"VWAP Order submitted: {success}")
    
    # Create POV order
    pov_order = POVOrder(
        order_id="POV_001",
        symbol="AAPL",
        side=OrderSide.BUY,
        order_type=OrderType.POV,
        quantity=Decimal('2000'),
        price=Decimal('149.50'),
        participation_rate=Decimal('0.1'),
        max_participation_rate=Decimal('0.2')
    )
    pov_order.execution_algorithm = 'pov'
    
    # Submit order
    success = manager.submit_order(pov_order)
    print(f"POV Order submitted: {success}")
    
    # Monitor orders
    await asyncio.sleep(5)
    
    # Get order status
    for order_id in ["TWAP_001", "VWAP_001", "POV_001"]:
        status = manager.get_order_status(order_id)
        print(f"Order {order_id} status: {status}")

if __name__ == "__main__":
    asyncio.run(test_order_manager())
