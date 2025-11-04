"""
Portfolio Management Module

Manages positions, calculates risk metrics, and tracks performance.
"""

import logging
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import numpy as np


logger = logging.getLogger("TradingBot.Portfolio")


class PositionStatus(Enum):
    """Position status enumeration."""
    OPEN = "OPEN"
    CLOSED = "CLOSED"
    PARTIAL = "PARTIAL"


@dataclass
class Trade:
    """Represents a single trade."""
    trade_id: int
    symbol: str
    action: str  # "BUY" or "SELL"
    quantity: int
    entry_price: float
    entry_time: datetime
    exit_price: Optional[float] = None
    exit_time: Optional[datetime] = None
    pnl: float = 0.0
    pnl_percent: float = 0.0
    status: PositionStatus = PositionStatus.OPEN
    
    def __post_init__(self):
        """Calculate P&L when trade is closed."""
        if self.exit_price and self.exit_time:
            self.pnl = (self.exit_price - self.entry_price) * self.quantity
            if self.entry_price > 0:
                self.pnl_percent = (self.exit_price - self.entry_price) / self.entry_price
            self.status = PositionStatus.CLOSED


@dataclass
class Position:
    """Represents an open position."""
    symbol: str
    quantity: int
    entry_price: float
    entry_time: datetime
    current_price: float = 0.0
    last_update: datetime = field(default_factory=datetime.now)
    
    @property
    def unrealized_pnl(self) -> float:
        """Calculate unrealized P&L."""
        return (self.current_price - self.entry_price) * self.quantity
    
    @property
    def unrealized_pnl_percent(self) -> float:
        """Calculate unrealized P&L percentage."""
        if self.entry_price == 0:
            return 0.0
        return (self.current_price - self.entry_price) / self.entry_price
    
    @property
    def position_value(self) -> float:
        """Calculate current position value."""
        return self.current_price * self.quantity


class PortfolioManager:
    """
    Manages portfolio, positions, and risk metrics.
    """
    
    def __init__(self, initial_capital: float, max_position_size: float = 0.05,
                 max_portfolio_risk: float = 0.02, max_drawdown: float = 0.10):
        """
        Initialize portfolio manager.
        
        Args:
            initial_capital: Initial account capital
            max_position_size: Maximum position as % of portfolio
            max_portfolio_risk: Maximum risk per trade as % of portfolio
            max_drawdown: Maximum allowed drawdown
        """
        self.initial_capital = initial_capital
        self.max_position_size = max_position_size
        self.max_portfolio_risk = max_portfolio_risk
        self.max_drawdown = max_drawdown
        
        self.current_cash = initial_capital
        self.positions: Dict[str, Position] = {}
        self.trade_history: List[Trade] = []
        self.equity_history: List[Tuple[datetime, float]] = []
        
        self.next_trade_id = 1
        self.peak_equity = initial_capital
        
        self.logger = logging.getLogger("TradingBot.Portfolio")
    
    @property
    def total_equity(self) -> float:
        """Calculate total portfolio equity."""
        positions_value = sum(pos.position_value for pos in self.positions.values())
        return self.current_cash + positions_value
    
    @property
    def portfolio_value(self) -> float:
        """Alias for total_equity."""
        return self.total_equity
    
    @property
    def positions_value(self) -> float:
        """Calculate total value of all positions."""
        return sum(pos.position_value for pos in self.positions.values())
    
    @property
    def cash_percent(self) -> float:
        """Calculate cash as percentage of portfolio."""
        if self.total_equity == 0:
            return 0.0
        return self.current_cash / self.total_equity
    
    @property
    def utilized_leverage(self) -> float:
        """Calculate utilized leverage."""
        if self.current_cash == 0:
            return 0.0
        return self.positions_value / abs(self.current_cash)
    
    def add_position(self, symbol: str, quantity: int, entry_price: float) -> None:
        """
        Add or update a position.
        
        Args:
            symbol: Stock symbol
            quantity: Number of shares
            entry_price: Entry price per share
        """
        if symbol in self.positions:
            # Update existing position
            pos = self.positions[symbol]
            total_quantity = pos.quantity + quantity
            total_cost = (pos.quantity * pos.entry_price) + (quantity * entry_price)
            avg_price = total_cost / total_quantity if total_quantity != 0 else entry_price
            
            pos.quantity = total_quantity
            pos.entry_price = avg_price
            pos.last_update = datetime.now()
        else:
            # Create new position
            self.positions[symbol] = Position(
                symbol=symbol,
                quantity=quantity,
                entry_price=entry_price,
                entry_time=datetime.now(),
                current_price=entry_price
            )
        
        self.logger.info(f"Added position: {quantity} {symbol} @ ${entry_price:.2f}")
    
    def close_position(self, symbol: str, exit_price: float) -> Optional[Trade]:
        """
        Close a position and record the trade.
        
        Args:
            symbol: Stock symbol
            exit_price: Exit price per share
            
        Returns:
            Closed trade record or None if position doesn't exist
        """
        if symbol not in self.positions:
            self.logger.warning(f"No position found for {symbol}")
            return None
        
        position = self.positions[symbol]
        trade = Trade(
            trade_id=self.next_trade_id,
            symbol=symbol,
            action="BUY" if position.quantity > 0 else "SELL",
            quantity=abs(position.quantity),
            entry_price=position.entry_price,
            entry_time=position.entry_time,
            exit_price=exit_price,
            exit_time=datetime.now()
        )
        
        self.next_trade_id += 1
        self.trade_history.append(trade)
        
        # Update cash
        self.current_cash += (exit_price - position.entry_price) * position.quantity
        
        # Remove position
        del self.positions[symbol]
        
        self.logger.info(f"Closed position: {symbol} @ ${exit_price:.2f}, P&L: ${trade.pnl:.2f}")
        
        return trade
    
    def update_price(self, symbol: str, current_price: float) -> None:
        """
        Update price for an open position.
        
        Args:
            symbol: Stock symbol
            current_price: Current market price
        """
        if symbol in self.positions:
            self.positions[symbol].current_price = current_price
            self.positions[symbol].last_update = datetime.now()
    
    def calculate_position_size(self, symbol: str, current_price: float, 
                               volatility: float = 0.01) -> Tuple[int, float]:
        """
        Calculate position size based on risk management rules.
        
        Args:
            symbol: Stock symbol
            current_price: Current price
            volatility: Stock volatility (default 1%)
            
        Returns:
            Tuple of (quantity, max_loss_dollars)
        """
        # Maximum position size
        max_size = self.total_equity * self.max_position_size
        
        # Risk-based sizing
        max_loss = self.total_equity * self.max_portfolio_risk
        stop_loss_pct = max(volatility * 2, 0.02)  # 2x volatility or 2% minimum
        stop_loss_dollars = current_price * stop_loss_pct
        
        if stop_loss_dollars > 0:
            risk_based_size = max_loss / stop_loss_dollars
        else:
            risk_based_size = float('inf')
        
        # Use the more conservative of the two limits
        max_shares = int(min(max_size / current_price, risk_based_size))
        max_loss = max_shares * stop_loss_dollars
        
        return max_shares, max_loss
    
    def calculate_metrics(self) -> Dict[str, float]:
        """
        Calculate performance metrics.
        
        Returns:
            Dictionary with various metrics
        """
        total_trades = len(self.trade_history)
        
        if total_trades == 0:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0.0,
                'total_pnl': 0.0,
                'avg_win': 0.0,
                'avg_loss': 0.0,
                'profit_factor': 0.0,
                'sharpe_ratio': 0.0,
                'max_drawdown': 0.0,
                'return_percent': 0.0
            }
        
        # Trade analysis
        winning_trades = [t for t in self.trade_history if t.pnl > 0]
        losing_trades = [t for t in self.trade_history if t.pnl < 0]
        
        total_pnl = sum(t.pnl for t in self.trade_history)
        
        win_rate = len(winning_trades) / total_trades if total_trades > 0 else 0.0
        avg_win = np.mean([t.pnl for t in winning_trades]) if winning_trades else 0.0
        avg_loss = np.mean([t.pnl for t in losing_trades]) if losing_trades else 0.0
        
        # Profit factor
        total_gains = sum(t.pnl for t in winning_trades)
        total_losses = abs(sum(t.pnl for t in losing_trades))
        profit_factor = total_gains / total_losses if total_losses > 0 else 0.0
        
        # Return
        return_percent = (self.total_equity - self.initial_capital) / self.initial_capital
        
        # Sharpe ratio (simplified)
        returns = [t.pnl_percent for t in self.trade_history if t.pnl_percent != 0]
        sharpe = self._calculate_sharpe_ratio(returns) if returns else 0.0
        
        # Max drawdown
        max_dd = self._calculate_max_drawdown()
        
        return {
            'total_trades': total_trades,
            'winning_trades': len(winning_trades),
            'losing_trades': len(losing_trades),
            'win_rate': win_rate,
            'total_pnl': total_pnl,
            'avg_win': avg_win,
            'avg_loss': avg_loss,
            'profit_factor': profit_factor,
            'sharpe_ratio': sharpe,
            'max_drawdown': max_dd,
            'return_percent': return_percent
        }
    
    def update_equity_history(self) -> None:
        """Record current equity to history."""
        self.equity_history.append((datetime.now(), self.total_equity))
        
        # Update peak
        if self.total_equity > self.peak_equity:
            self.peak_equity = self.total_equity
    
    def can_open_position(self, symbol: str, quantity: int, current_price: float) -> Tuple[bool, str]:
        """
        Check if a new position can be opened.
        
        Args:
            symbol: Stock symbol
            quantity: Desired quantity
            current_price: Current price
            
        Returns:
            Tuple of (can_open, reason)
        """
        required_capital = quantity * current_price
        
        # Check cash availability
        if required_capital > self.current_cash:
            return False, "Insufficient cash"
        
        # Check position size limit
        position_pct = required_capital / self.total_equity
        if position_pct > self.max_position_size:
            return False, "Position exceeds maximum size limit"
        
        # Check drawdown
        current_dd = self._calculate_max_drawdown()
        if current_dd < -self.max_drawdown:
            return False, "Maximum drawdown reached"
        
        # Check max concurrent positions
        if len(self.positions) >= 10:  # Configurable
            return False, "Maximum concurrent positions reached"
        
        return True, "OK"
    
    def _calculate_sharpe_ratio(self, returns: List[float], risk_free_rate: float = 0.04) -> float:
        """Calculate Sharpe ratio."""
        if not returns or np.std(returns) == 0:
            return 0.0
        
        excess_returns = np.array(returns) - (risk_free_rate / 252)
        sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(252)
        return float(sharpe)
    
    def _calculate_max_drawdown(self) -> float:
        """Calculate maximum drawdown."""
        if len(self.equity_history) == 0:
            return 0.0
        
        equity_values = np.array([e[1] for e in self.equity_history])
        cummax = np.maximum.accumulate(equity_values)
        drawdown = (equity_values - cummax) / cummax
        
        return float(np.min(drawdown)) if len(drawdown) > 0 else 0.0
    
    def get_position_summary(self) -> Dict[str, Dict[str, float]]:
        """
        Get summary of all open positions.
        
        Returns:
            Dictionary with position details
        """
        summary = {}
        for symbol, position in self.positions.items():
            summary[symbol] = {
                'quantity': position.quantity,
                'entry_price': position.entry_price,
                'current_price': position.current_price,
                'position_value': position.position_value,
                'unrealized_pnl': position.unrealized_pnl,
                'unrealized_pnl_percent': position.unrealized_pnl_percent
            }
        return summary
