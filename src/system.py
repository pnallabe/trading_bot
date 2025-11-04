"""
Main Trading System Controller

Orchestrates all components and manages the trading system lifecycle.
"""

import logging
import time
import threading
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from queue import Queue, Empty
import json

from src.ib_connection.connection import IBConnection, ContractBuilder, OrderBuilder
from src.indicators.indicators import TechnicalIndicators
from src.strategies.strategies import (
    BaseStrategy, MACDRSICrossoverStrategy, 
    BollingerBandsBreakoutStrategy, EMAMomentumStrategy,
    SignalType
)
from src.portfolio.portfolio import PortfolioManager
from src.data_processing.processor import MarketDataAggregator
from src.utils import setup_logging, load_config


logger = logging.getLogger("TradingBot.Controller")


class TradeExecutor:
    """Handles order execution and trade management."""
    
    def __init__(self, ib_connection: IBConnection, portfolio: PortfolioManager):
        """
        Initialize executor.
        
        Args:
            ib_connection: IB connection instance
            portfolio: Portfolio manager instance
        """
        self.ib = ib_connection
        self.portfolio = portfolio
        self.logger = logging.getLogger("TradingBot.Executor")
        
        self.pending_orders: Dict[int, Dict] = {}
        self.order_count = 0
    
    def execute_buy(self, symbol: str, quantity: int, current_price: float) -> Optional[int]:
        """
        Execute a buy order.
        
        Args:
            symbol: Stock symbol
            quantity: Number of shares
            current_price: Current market price
            
        Returns:
            Order ID or None if failed
        """
        # Check if we can open position
        can_open, reason = self.portfolio.can_open_position(symbol, quantity, current_price)
        if not can_open:
            self.logger.warning(f"Cannot open position for {symbol}: {reason}")
            return None
        
        try:
            # Build contract and order
            contract = ContractBuilder.stock_contract(symbol)
            order = OrderBuilder.market_order("BUY", quantity)
            
            # Place order
            order_id = self.ib.place_order(contract, order)
            
            if order_id > 0:
                # Update portfolio
                self.portfolio.add_position(symbol, quantity, current_price)
                self.portfolio.current_cash -= quantity * current_price
                
                self.pending_orders[order_id] = {
                    'symbol': symbol,
                    'action': 'BUY',
                    'quantity': quantity,
                    'price': current_price,
                    'timestamp': datetime.now()
                }
                
                self.logger.info(f"BUY order placed: {quantity} {symbol} @ ${current_price:.2f} "
                               f"(Order ID: {order_id})")
                return order_id
        
        except Exception as e:
            self.logger.error(f"Error executing buy order for {symbol}: {e}")
        
        return None
    
    def execute_sell(self, symbol: str, current_price: float) -> Optional[int]:
        """
        Execute a sell order to close position.
        
        Args:
            symbol: Stock symbol
            current_price: Current market price
            
        Returns:
            Order ID or None if failed
        """
        if symbol not in self.portfolio.positions:
            self.logger.warning(f"No position to sell for {symbol}")
            return None
        
        try:
            position = self.portfolio.positions[symbol]
            quantity = position.quantity
            
            # Build contract and order
            contract = ContractBuilder.stock_contract(symbol)
            order = OrderBuilder.market_order("SELL", quantity)
            
            # Place order
            order_id = self.ib.place_order(contract, order)
            
            if order_id > 0:
                # Record trade
                trade = self.portfolio.close_position(symbol, current_price)
                
                self.pending_orders[order_id] = {
                    'symbol': symbol,
                    'action': 'SELL',
                    'quantity': quantity,
                    'price': current_price,
                    'timestamp': datetime.now()
                }
                
                self.logger.info(f"SELL order placed: {quantity} {symbol} @ ${current_price:.2f} "
                               f"(Order ID: {order_id}, P&L: ${trade.pnl:.2f})")
                return order_id
        
        except Exception as e:
            self.logger.error(f"Error executing sell order for {symbol}: {e}")
        
        return None


class TradingSystem:
    """
    Main trading system orchestrator.
    Manages all components and system lifecycle.
    """
    
    def __init__(self, config_path: str = "config/trading_config.yaml"):
        """
        Initialize trading system.
        
        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = load_config(config_path)
        
        # Setup logging
        log_config = self.config.get('logging', {})
        self.logger = setup_logging(
            log_config.get('level', 'INFO'),
            log_config.get('log_file', 'logs/trading_bot.log')
        )
        
        self.logger.info("Initializing Trading System...")
        
        # Initialize components
        ib_config = self.config.get('ib_connection', {})
        self.ib = IBConnection(
            host=ib_config.get('host', '127.0.0.1'),
            port=ib_config.get('port', 7497),
            client_id=ib_config.get('client_id', 1),
            timeout=ib_config.get('timeout', 30)
        )
        
        account_config = self.config.get('account', {})
        self.portfolio = PortfolioManager(
            initial_capital=account_config.get('initial_capital', 100000),
            max_position_size=account_config.get('max_position_size', 0.05),
            max_portfolio_risk=account_config.get('max_portfolio_risk', 0.02),
            max_drawdown=account_config.get('max_drawdown', 0.10)
        )
        
        self.executor = TradeExecutor(self.ib, self.portfolio)
        self.data_aggregator = MarketDataAggregator()
        
        # Initialize strategies
        self.strategies: Dict[str, BaseStrategy] = self._init_strategies()
        
        # System state
        self.is_running = False
        self._stop_event = threading.Event()
        self.market_data_subscriptions: Dict[str, int] = {}
        self.last_signal_time: Dict[str, datetime] = {}
        self.signal_throttle_seconds = 60  # Minimum time between signals per symbol
    
    def _init_strategies(self) -> Dict[str, BaseStrategy]:
        """Initialize trading strategies."""
        strategies = {}
        strategies_config = self.config.get('strategies', [])
        
        for strategy_config in strategies_config:
            if not strategy_config.get('enabled', True):
                continue
            
            name = strategy_config.get('name', '')
            symbols = strategy_config.get('symbols', [])
            
            indicators_cfg = self.config.get('indicators', {})
            
            if name == 'macd_rsi_crossover':
                strategies[name] = MACDRSICrossoverStrategy(
                    symbols,
                    ema_fast=indicators_cfg.get('ema_fast', 12),
                    ema_slow=indicators_cfg.get('ema_slow', 26),
                    macd_signal=indicators_cfg.get('macd_signal', 9),
                    rsi_period=indicators_cfg.get('rsi_period', 14),
                    bollinger_period=indicators_cfg.get('bollinger_period', 20)
                )
            elif name == 'bollinger_bands_breakout':
                strategies[name] = BollingerBandsBreakoutStrategy(
                    symbols,
                    bollinger_period=indicators_cfg.get('bollinger_period', 20),
                    bollinger_std=indicators_cfg.get('bollinger_std', 2.0),
                    rsi_period=indicators_cfg.get('rsi_period', 14)
                )
            elif name == 'ema_momentum':
                strategies[name] = EMAMomentumStrategy(
                    symbols,
                    ema_fast=indicators_cfg.get('ema_fast', 12),
                    ema_slow=indicators_cfg.get('ema_slow', 26),
                    ema_signal=indicators_cfg.get('macd_signal', 9)
                )
            
            self.logger.info(f"Initialized strategy: {name} for {symbols}")
        
        return strategies
    
    def connect(self) -> bool:
        """
        Connect to Interactive Brokers.
        
        Returns:
            True if successful
        """
        self.logger.info("Connecting to Interactive Brokers...")
        
        if not self.ib.connect():
            self.logger.error("Failed to connect to Interactive Brokers")
            return False
        
        self.logger.info("Successfully connected to IB")
        return True
    
    def disconnect(self) -> None:
        """Disconnect from Interactive Brokers."""
        self.logger.info("Disconnecting from IB...")
        self.stop()
        self.ib.disconnect()
        self.logger.info("Disconnected from IB")
    
    def start(self) -> None:
        """Start the trading system."""
        if self.is_running:
            self.logger.warning("System already running")
            return
        
        self.logger.info("Starting Trading System...")
        self.is_running = True
        self._stop_event.clear()
        
        # Subscribe to market data for all strategy symbols
        all_symbols = set()
        for strategy in self.strategies.values():
            all_symbols.update(strategy.symbols)
        
        for symbol in all_symbols:
            self._subscribe_market_data(symbol)
        
        # Start main loop
        self.main_loop()
    
    def stop(self) -> None:
        """Stop the trading system."""
        if not self.is_running:
            return
        
        self.logger.info("Stopping Trading System...")
        self.is_running = False
        self._stop_event.set()
        
        # Unsubscribe from market data
        for req_id in self.market_data_subscriptions.values():
            self.ib.cancel_market_data(req_id)
    
    def _subscribe_market_data(self, symbol: str) -> None:
        """Subscribe to market data for a symbol."""
        try:
            req_id = self.ib.request_market_data(
                ContractBuilder.stock_contract(symbol)
            )
            self.market_data_subscriptions[symbol] = req_id
            self.logger.info(f"Subscribed to market data: {symbol}")
        except Exception as e:
            self.logger.error(f"Error subscribing to {symbol}: {e}")
    
    def main_loop(self) -> None:
        """Main system loop."""
        self.logger.info("Main loop started")
        
        while self.is_running and not self._stop_event.is_set():
            try:
                # Process market data
                self._process_market_data()
                
                # Process orders
                self._process_orders()
                
                # Run strategies and generate signals
                self._process_signals()
                
                # Update portfolio
                self.portfolio.update_equity_history()
                
                # Small delay to prevent CPU spinning
                time.sleep(0.5)
            
            except Exception as e:
                self.logger.error(f"Error in main loop: {e}")
                time.sleep(1)
        
        self.logger.info("Main loop stopped")
    
    def _process_market_data(self) -> None:
        """Process incoming market data."""
        max_iterations = 100
        iterations = 0
        
        while iterations < max_iterations:
            event = self.ib.get_next_data_event(timeout=0.01)
            
            if event is None:
                break
            
            iterations += 1
            
            try:
                if event['type'] == 'tickPrice':
                    # Update current price for symbol
                    tick_type = event.get('tickType')
                    price = event.get('price')
                    # Map request ID to symbol if needed
                
                elif event['type'] == 'historicalData':
                    # Process historical bar
                    pass
                
                elif event['type'] == 'historicalDataEnd':
                    # Historical data complete
                    pass
            
            except Exception as e:
                self.logger.error(f"Error processing market data: {e}")
    
    def _process_orders(self) -> None:
        """Process order status updates."""
        max_iterations = 100
        iterations = 0
        
        while iterations < max_iterations:
            event = self.ib.get_next_order_event(timeout=0.01)
            
            if event is None:
                break
            
            iterations += 1
            
            try:
                if event['type'] == 'orderStatus':
                    order_id = event.get('orderId')
                    status = event.get('status')
                    filled = event.get('filled', 0)
                    
                    self.logger.debug(f"Order {order_id} status: {status}, "
                                    f"filled: {filled}")
                
                elif event['type'] == 'execDetails':
                    # Trade executed
                    pass
            
            except Exception as e:
                self.logger.error(f"Error processing order: {e}")
    
    def _process_signals(self) -> None:
        """Run strategies and process signals."""
        current_time = datetime.now()
        
        for strategy_name, strategy in self.strategies.items():
            try:
                for symbol in strategy.symbols:
                    # Check if enough time has passed since last signal
                    last_signal = self.last_signal_time.get(symbol, 
                                                           current_time - timedelta(seconds=self.signal_throttle_seconds))
                    
                    if (current_time - last_signal).seconds < self.signal_throttle_seconds:
                        continue
                    
                    # Get price data from cache
                    last_price = self.data_aggregator.cache.get_last_price(symbol)
                    
                    if last_price is None:
                        continue
                    
                    # Analyze signal
                    price_data = {
                        'close': last_price,
                        'high': last_price,
                        'low': last_price
                    }
                    
                    signal = strategy.analyze(symbol, price_data)
                    
                    if signal:
                        self._execute_signal(signal)
                        self.last_signal_time[symbol] = current_time
            
            except Exception as e:
                self.logger.error(f"Error processing strategy {strategy_name}: {e}")
    
    def _execute_signal(self, signal) -> None:
        """Execute a trading signal."""
        symbol = signal.symbol
        current_price = self.data_aggregator.cache.get_last_price(symbol)
        
        if current_price is None:
            return
        
        self.logger.info(f"Signal: {signal.signal_type.name} {symbol} "
                        f"(Strength: {signal.strength:.2f}, Reason: {signal.reason})")
        
        trading_cfg = self.config.get('trading', {})
        
        if signal.signal_type == SignalType.BUY:
            quantity = int(trading_cfg.get('default_trade_size', 10000) / current_price)
            self.executor.execute_buy(symbol, quantity, current_price)
        
        elif signal.signal_type == SignalType.SELL:
            self.executor.execute_sell(symbol, current_price)
    
    def get_status(self) -> Dict:
        """
        Get current system status.
        
        Returns:
            Dictionary with status information
        """
        metrics = self.portfolio.calculate_metrics()
        
        return {
            'timestamp': datetime.now().isoformat(),
            'is_running': self.is_running,
            'is_connected': self.ib.is_connected,
            'portfolio': {
                'total_equity': self.portfolio.total_equity,
                'cash': self.portfolio.current_cash,
                'positions_value': self.portfolio.positions_value,
                'open_positions': len(self.portfolio.positions)
            },
            'performance': metrics,
            'strategies_active': list(self.strategies.keys()),
            'subscriptions': len(self.market_data_subscriptions)
        }
    
    def print_status(self) -> None:
        """Print current system status."""
        status = self.get_status()
        
        print("\n" + "="*60)
        print("TRADING SYSTEM STATUS")
        print("="*60)
        print(f"Timestamp: {status['timestamp']}")
        print(f"Running: {status['is_running']}")
        print(f"Connected: {status['is_connected']}")
        print()
        print("PORTFOLIO")
        print("-"*60)
        print(f"Total Equity: ${status['portfolio']['total_equity']:,.2f}")
        print(f"Cash: ${status['portfolio']['cash']:,.2f}")
        print(f"Positions Value: ${status['portfolio']['positions_value']:,.2f}")
        print(f"Open Positions: {status['portfolio']['open_positions']}")
        print()
        print("PERFORMANCE")
        print("-"*60)
        print(f"Total Trades: {status['performance']['total_trades']}")
        print(f"Win Rate: {status['performance']['win_rate']:.1%}")
        print(f"Total P&L: ${status['performance']['total_pnl']:,.2f}")
        print(f"Sharpe Ratio: {status['performance']['sharpe_ratio']:.2f}")
        print(f"Max Drawdown: {status['performance']['max_drawdown']:.1%}")
        print("="*60 + "\n")


def main():
    """Main entry point for the trading system."""
    try:
        # Create and initialize system
        system = TradingSystem()
        
        # Connect to IB
        if not system.connect():
            return
        
        # Start trading
        system.start()
    
    except KeyboardInterrupt:
        print("\nShutting down...")
        system.disconnect()
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)


if __name__ == "__main__":
    main()
