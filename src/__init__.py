"""Trading Bot - Algorithmic Trading System for Interactive Brokers"""

__version__ = "0.1.0"
__author__ = "Trading Bot Team"

from src.system import TradingSystem
from src.ib_connection.connection import IBConnection
from src.portfolio.portfolio import PortfolioManager
from src.indicators.indicators import TechnicalIndicators

__all__ = [
    'TradingSystem',
    'IBConnection',
    'PortfolioManager',
    'TechnicalIndicators'
]
