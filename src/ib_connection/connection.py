"""
Interactive Brokers API Connection Module

Handles all communication with Interactive Brokers API for paper trading.
Provides connection management, error handling, and market data subscription.
"""

import logging
from typing import Dict, List, Optional, Callable, Any
from abc import ABC, abstractmethod
from threading import Thread, Lock, Event
from queue import Queue, Empty
from datetime import datetime, timedelta
import time

from ibapi.client import EClient
from ibapi.wrapper import EWrapper
from ibapi.contract import Contract
from ibapi.order import Order
from ibapi.common import BarData
import numpy as np


logger = logging.getLogger("TradingBot.IBConnection")


class ContractBuilder:
    """Helper class to build IB contracts."""
    
    @staticmethod
    def stock_contract(symbol: str, exchange: str = "SMART", currency: str = "USD") -> Contract:
        """
        Create a stock contract.
        
        Args:
            symbol: Stock ticker symbol
            exchange: Exchange name (SMART for auto-selection)
            currency: Currency code
            
        Returns:
            Contract object
        """
        contract = Contract()
        contract.symbol = symbol
        contract.secType = "STK"
        contract.exchange = exchange
        contract.currency = currency
        return contract
    
    @staticmethod
    def etf_contract(symbol: str, exchange: str = "SMART", currency: str = "USD") -> Contract:
        """Create an ETF contract."""
        contract = Contract()
        contract.symbol = symbol
        contract.secType = "STK"  # ETFs are treated as stocks
        contract.exchange = exchange
        contract.currency = currency
        return contract
    
    @staticmethod
    def index_contract(symbol: str, exchange: str = "CBOE", currency: str = "USD") -> Contract:
        """Create an index contract."""
        contract = Contract()
        contract.symbol = symbol
        contract.secType = "IND"
        contract.exchange = exchange
        contract.currency = currency
        return contract


class OrderBuilder:
    """Helper class to build orders."""
    
    @staticmethod
    def market_order(action: str, quantity: int) -> Order:
        """
        Create a market order.
        
        Args:
            action: "BUY" or "SELL"
            quantity: Number of shares
            
        Returns:
            Order object
        """
        order = Order()
        order.action = action
        order.orderType = "MKT"
        order.totalQuantity = quantity
        return order
    
    @staticmethod
    def limit_order(action: str, quantity: int, limit_price: float) -> Order:
        """Create a limit order."""
        order = Order()
        order.action = action
        order.orderType = "LMT"
        order.totalQuantity = quantity
        order.lmtPrice = limit_price
        return order
    
    @staticmethod
    def stop_loss_order(action: str, quantity: int, stop_price: float) -> Order:
        """Create a stop-loss order."""
        order = Order()
        order.action = action
        order.orderType = "STP"
        order.totalQuantity = quantity
        order.auxPrice = stop_price
        return order
    
    @staticmethod
    def trailing_stop_order(action: str, quantity: int, trailing_percent: float) -> Order:
        """Create a trailing stop order."""
        order = Order()
        order.action = action
        order.orderType = "TRAIL"
        order.totalQuantity = quantity
        order.trailingPercent = trailing_percent
        return order


class IBWrapper(EWrapper):
    """
    Wrapper for Interactive Brokers API callbacks.
    Handles all market data and order events.
    """
    
    def __init__(self):
        super().__init__()
        self.data_queue = Queue()
        self.order_queue = Queue()
        self.error_queue = Queue()
        self.account_queue = Queue()
        self.logger = logging.getLogger("TradingBot.IBWrapper")
    
    def tickPrice(self, reqId: int, tickType: int, price: float, attrib) -> None:
        """Receive tick price updates."""
        self.data_queue.put({
            'type': 'tickPrice',
            'reqId': reqId,
            'tickType': tickType,
            'price': price
        })
    
    def tickSize(self, reqId: int, tickType: int, size: int) -> None:
        """Receive tick size updates."""
        self.data_queue.put({
            'type': 'tickSize',
            'reqId': reqId,
            'tickType': tickType,
            'size': size
        })
    
    def tickString(self, reqId: int, tickType: int, value: str) -> None:
        """Receive tick string updates."""
        self.data_queue.put({
            'type': 'tickString',
            'reqId': reqId,
            'tickType': tickType,
            'value': value
        })
    
    def historicalData(self, reqId: int, bar: BarData) -> None:
        """Receive historical bar data."""
        self.data_queue.put({
            'type': 'historicalData',
            'reqId': reqId,
            'bar': bar
        })
    
    def historicalDataEnd(self, reqId: int, start: str, end: str) -> None:
        """Historical data request completed."""
        self.data_queue.put({
            'type': 'historicalDataEnd',
            'reqId': reqId,
            'start': start,
            'end': end
        })
    
    def orderStatus(self, orderId: int, status: str, filled: float, remaining: float,
                   avgFillPrice: float, permId: int, parentId: int, lastFillPrice: float,
                   clientId: int, whyHeld: str, mktCapPrice: float) -> None:
        """Receive order status updates."""
        self.order_queue.put({
            'type': 'orderStatus',
            'orderId': orderId,
            'status': status,
            'filled': filled,
            'remaining': remaining,
            'avgFillPrice': avgFillPrice
        })
    
    def execDetails(self, reqId: int, contract: Contract, execution) -> None:
        """Receive execution details."""
        self.order_queue.put({
            'type': 'execDetails',
            'reqId': reqId,
            'contract': contract,
            'execution': execution
        })
    
    def updateAccountValue(self, key: str, val: str, currency: str, accountName: str) -> None:
        """Receive account value updates."""
        self.account_queue.put({
            'type': 'accountValue',
            'key': key,
            'value': val,
            'currency': currency,
            'account': accountName
        })
    
    def error(self, reqId: int, errorCode: int, errorString: str, advancedOrderRejectJson: str = "") -> None:
        """Receive error messages."""
        error_msg = f"Error {errorCode}: {errorString}"
        if reqId != -1:
            error_msg += f" (Request {reqId})"
        
        self.error_queue.put({
            'type': 'error',
            'reqId': reqId,
            'code': errorCode,
            'message': errorString
        })
        
        self.logger.warning(error_msg)
    
    def connectionClosed(self) -> None:
        """Connection closed."""
        self.logger.warning("IB Connection closed")
        self.error_queue.put({
            'type': 'connectionClosed'
        })


class IBConnection:
    """
    Main Interactive Brokers connection manager.
    Handles API communication and provides market data/order management.
    """
    
    def __init__(self, host: str = "127.0.0.1", port: int = 7497, client_id: int = 1, timeout: int = 30):
        """
        Initialize IB connection.
        
        Args:
            host: IB Gateway/TWS host
            port: IB Gateway/TWS port (7497 for paper, 7496 for live)
            client_id: Unique client ID
            timeout: Connection timeout in seconds
        """
        self.host = host
        self.port = port
        self.client_id = client_id
        self.timeout = timeout
        
        self.wrapper = IBWrapper()
        self.client = EClient(self.wrapper)
        
        self.logger = logging.getLogger("TradingBot.IBConnection")
        
        self.connection_lock = Lock()
        self.is_connected = False
        self.account_code = None
        self.portfolio: Dict[str, Dict[str, Any]] = {}
        self.market_data: Dict[int, Dict[str, Any]] = {}
        
        self.next_order_id = None
        self.next_request_id = 10000
        
        self._reader_thread: Optional[Thread] = None
        self._stop_event = Event()
    
    def connect(self) -> bool:
        """
        Establish connection to Interactive Brokers.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            with self.connection_lock:
                if self.is_connected:
                    self.logger.warning("Already connected to IB")
                    return True
                
                self.logger.info(f"Connecting to IB at {self.host}:{self.port}...")
                self.client.connect(self.host, self.port, self.client_id)
                
                # Start reader thread
                self._stop_event.clear()
                self._reader_thread = Thread(target=self._run_reader, daemon=True)
                self._reader_thread.start()
                
                # Wait for connection confirmation
                start_time = datetime.now()
                while not self.is_connected and (datetime.now() - start_time).seconds < self.timeout:
                    time.sleep(0.1)
                
                if not self.is_connected:
                    self.logger.error(f"Failed to connect to IB within {self.timeout} seconds")
                    return False
                
                self.logger.info("Successfully connected to IB")
                
                # Request current time to verify connection
                self.client.reqCurrentTime()
                
                # Request open orders and portfolio
                self.client.reqOpenOrders()
                self.client.reqAllOpenOrders()
                
                return True
                
        except Exception as e:
            self.logger.error(f"Connection error: {e}")
            return False
    
    def disconnect(self) -> None:
        """Disconnect from Interactive Brokers."""
        with self.connection_lock:
            if not self.is_connected:
                return
            
            self.logger.info("Disconnecting from IB...")
            self._stop_event.set()
            self.client.disconnect()
            
            if self._reader_thread and self._reader_thread.is_alive():
                self._reader_thread.join(timeout=5)
            
            self.is_connected = False
            self.logger.info("Disconnected from IB")
    
    def _run_reader(self) -> None:
        """Run the API message reader in a separate thread."""
        try:
            while not self._stop_event.is_set():
                self.client.run()
        except Exception as e:
            self.logger.error(f"Reader thread error: {e}")
        finally:
            self.is_connected = False
    
    def request_market_data(self, contract: Contract, generic_tick_list: str = "") -> int:
        """
        Request real-time market data for a contract.
        
        Args:
            contract: Contract object
            generic_tick_list: Specific tick types to request
            
        Returns:
            Request ID
        """
        if not self.is_connected:
            self.logger.error("Not connected to IB")
            return -1
        
        req_id = self._get_next_request_id()
        self.client.reqMktData(req_id, contract, generic_tick_list, False, False, [])
        
        self.logger.info(f"Requested market data for {contract.symbol} (req_id={req_id})")
        return req_id
    
    def cancel_market_data(self, req_id: int) -> None:
        """Cancel market data subscription."""
        if self.is_connected:
            self.client.cancelMktData(req_id)
            self.logger.info(f"Cancelled market data (req_id={req_id})")
    
    def request_historical_data(self, req_id: int, contract: Contract, 
                               end_datetime: str = "", duration: str = "1 D", 
                               bar_size: str = "5 mins", what_to_show: str = "TRADES",
                               use_rth: int = 1) -> None:
        """
        Request historical bar data.
        
        Args:
            req_id: Request ID
            contract: Contract object
            end_datetime: End time (empty string for now)
            duration: Duration (e.g., "1 D", "1 W", "1 M")
            bar_size: Bar size (e.g., "1 min", "5 mins", "1 hour", "1 day")
            what_to_show: Data type ("TRADES", "MIDPOINT", "BID", "ASK")
            use_rth: 1 for regular trading hours only
        """
        if not self.is_connected:
            self.logger.error("Not connected to IB")
            return
        
        self.client.reqHistoricalData(
            req_id, contract, end_datetime, duration, bar_size, what_to_show,
            use_rth, 1, False, []
        )
        
        self.logger.info(f"Requested historical data for {contract.symbol} "
                        f"({duration}, {bar_size})")
    
    def place_order(self, contract: Contract, order: Order) -> int:
        """
        Place an order.
        
        Args:
            contract: Contract to trade
            order: Order object
            
        Returns:
            Order ID
        """
        if not self.is_connected:
            self.logger.error("Not connected to IB")
            return -1
        
        if self.next_order_id is None:
            self.logger.error("Order ID not yet received from IB")
            return -1
        
        order_id = self.next_order_id
        self.next_order_id += 1
        
        self.client.placeOrder(order_id, contract, order)
        
        action = order.action
        qty = order.totalQuantity
        self.logger.info(f"Placed order: {action} {qty} {contract.symbol} "
                        f"(Order ID: {order_id})")
        
        return order_id
    
    def cancel_order(self, order_id: int) -> None:
        """Cancel an open order."""
        if self.is_connected:
            self.client.cancelOrder(order_id)
            self.logger.info(f"Cancelled order {order_id}")
    
    def get_next_data_event(self, timeout: float = 0.5) -> Optional[Dict[str, Any]]:
        """
        Get next data event from queue.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            Event dictionary or None
        """
        try:
            return self.wrapper.data_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def get_next_order_event(self, timeout: float = 0.5) -> Optional[Dict[str, Any]]:
        """Get next order event from queue."""
        try:
            return self.wrapper.order_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def get_next_account_event(self, timeout: float = 0.5) -> Optional[Dict[str, Any]]:
        """Get next account event from queue."""
        try:
            return self.wrapper.account_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def get_next_error(self, timeout: float = 0.5) -> Optional[Dict[str, Any]]:
        """Get next error from queue."""
        try:
            return self.wrapper.error_queue.get(timeout=timeout)
        except Empty:
            return None
    
    def _get_next_request_id(self) -> int:
        """Get next available request ID."""
        req_id = self.next_request_id
        self.next_request_id += 1
        return req_id
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()
