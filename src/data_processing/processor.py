"""
Data Processing Module

Handles market data processing, storage, and caching.
"""

import logging
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from collections import deque


logger = logging.getLogger("TradingBot.DataProcessing")


@dataclass
class BarData:
    """OHLCV bar data."""
    symbol: str
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int
    
    @property
    def hl_avg(self) -> float:
        """Average of high and low."""
        return (self.high + self.low) / 2.0
    
    @property
    def hlc_avg(self) -> float:
        """Average of high, low, and close."""
        return (self.high + self.low + self.close) / 3.0


@dataclass
class Tick:
    """Tick data."""
    symbol: str
    timestamp: datetime
    bid: float
    ask: float
    bid_size: int
    ask_size: int
    last_price: Optional[float] = None
    last_size: Optional[int] = None
    
    @property
    def mid(self) -> float:
        """Midpoint between bid and ask."""
        return (self.bid + self.ask) / 2.0


class DataCache:
    """Cache for market data."""
    
    def __init__(self, max_size: int = 1000):
        """
        Initialize cache.
        
        Args:
            max_size: Maximum items to keep per symbol
        """
        self.max_size = max_size
        self.bar_cache: Dict[str, deque] = {}
        self.tick_cache: Dict[str, deque] = {}
        self.price_cache: Dict[str, float] = {}
        self.volume_cache: Dict[str, int] = {}
    
    def add_bar(self, symbol: str, bar: BarData) -> None:
        """Add bar data to cache."""
        if symbol not in self.bar_cache:
            self.bar_cache[symbol] = deque(maxlen=self.max_size)
        
        self.bar_cache[symbol].append(bar)
        self.price_cache[symbol] = bar.close
        self.volume_cache[symbol] = bar.volume
    
    def add_tick(self, symbol: str, tick: Tick) -> None:
        """Add tick data to cache."""
        if symbol not in self.tick_cache:
            self.tick_cache[symbol] = deque(maxlen=self.max_size)
        
        self.tick_cache[symbol].append(tick)
        if tick.last_price:
            self.price_cache[symbol] = tick.last_price
    
    def get_bars(self, symbol: str, limit: Optional[int] = None) -> List[BarData]:
        """Get bar data."""
        if symbol not in self.bar_cache:
            return []
        
        bars = list(self.bar_cache[symbol])
        if limit:
            bars = bars[-limit:]
        
        return bars
    
    def get_ticks(self, symbol: str, limit: Optional[int] = None) -> List[Tick]:
        """Get tick data."""
        if symbol not in self.tick_cache:
            return []
        
        ticks = list(self.tick_cache[symbol])
        if limit:
            ticks = ticks[-limit:]
        
        return ticks
    
    def get_last_price(self, symbol: str) -> Optional[float]:
        """Get last known price."""
        return self.price_cache.get(symbol)
    
    def get_last_volume(self, symbol: str) -> Optional[int]:
        """Get last volume."""
        return self.volume_cache.get(symbol)
    
    def clear(self) -> None:
        """Clear all cache."""
        self.bar_cache.clear()
        self.tick_cache.clear()
        self.price_cache.clear()
        self.volume_cache.clear()


class DataProcessor:
    """Processes and aggregates market data."""
    
    @staticmethod
    def calculate_volatility(bars: List[BarData], period: int = 20) -> float:
        """
        Calculate historical volatility.
        
        Args:
            bars: List of bar data
            period: Lookback period
            
        Returns:
            Volatility as percentage
        """
        if len(bars) < period:
            return 0.0
        
        import numpy as np
        
        closes = np.array([bar.close for bar in bars[-period:]])
        returns = np.diff(np.log(closes))
        volatility = np.std(returns) * np.sqrt(252)  # Annualized
        
        return float(volatility)
    
    @staticmethod
    def calculate_atr(bars: List[BarData], period: int = 14) -> float:
        """
        Calculate Average True Range.
        
        Args:
            bars: List of bar data
            period: ATR period
            
        Returns:
            ATR value
        """
        if len(bars) < period:
            return 0.0
        
        import numpy as np
        
        bars = bars[-period:]
        true_ranges = []
        
        for i, bar in enumerate(bars):
            if i == 0:
                tr = bar.high - bar.low
            else:
                tr = max(
                    bar.high - bar.low,
                    abs(bar.high - bars[i-1].close),
                    abs(bar.low - bars[i-1].close)
                )
            true_ranges.append(tr)
        
        atr = np.mean(true_ranges)
        return float(atr)
    
    @staticmethod
    def calculate_vwap(bars: List[BarData]) -> float:
        """
        Calculate Volume Weighted Average Price.
        
        Args:
            bars: List of bar data
            
        Returns:
            VWAP value
        """
        if not bars:
            return 0.0
        
        import numpy as np
        
        typical_prices = np.array([bar.hlc_avg for bar in bars])
        volumes = np.array([bar.volume for bar in bars])
        
        vwap = np.sum(typical_prices * volumes) / np.sum(volumes)
        
        return float(vwap)
    
    @staticmethod
    def detect_trend(bars: List[BarData], period: int = 20) -> str:
        """
        Detect trend direction.
        
        Args:
            bars: List of bar data
            period: Period for trend detection
            
        Returns:
            "UP", "DOWN", or "SIDEWAYS"
        """
        if len(bars) < period:
            return "SIDEWAYS"
        
        import numpy as np
        
        closes = np.array([bar.close for bar in bars[-period:]])
        
        # Linear regression slope
        x = np.arange(len(closes))
        slope = np.polyfit(x, closes, 1)[0]
        
        # Volatility
        volatility = np.std(closes)
        avg_price = np.mean(closes)
        
        threshold = volatility * 0.5
        
        if slope > threshold / len(closes):
            return "UP"
        elif slope < -threshold / len(closes):
            return "DOWN"
        else:
            return "SIDEWAYS"
    
    @staticmethod
    def detect_support_resistance(bars: List[BarData], period: int = 20) -> Dict[str, float]:
        """
        Detect support and resistance levels.
        
        Args:
            bars: List of bar data
            period: Period for detection
            
        Returns:
            Dictionary with 'support' and 'resistance' levels
        """
        if len(bars) < period:
            return {'support': 0.0, 'resistance': 0.0}
        
        bars = bars[-period:]
        lows = [bar.low for bar in bars]
        highs = [bar.high for bar in bars]
        
        support = min(lows)
        resistance = max(highs)
        
        return {
            'support': support,
            'resistance': resistance
        }


class MarketDataAggregator:
    """Aggregates market data from multiple sources."""
    
    def __init__(self):
        """Initialize aggregator."""
        self.cache = DataCache()
        self.data_processor = DataProcessor()
        self.logger = logging.getLogger("TradingBot.DataAggregator")
    
    def process_bar(self, symbol: str, bar_data: Dict) -> BarData:
        """
        Process bar data from IB.
        
        Args:
            symbol: Stock symbol
            bar_data: Bar data dictionary
            
        Returns:
            Processed BarData object
        """
        # Extract from IB BarData object or dict
        if hasattr(bar_data, 'date'):
            timestamp = datetime.fromisoformat(bar_data.date)
        else:
            timestamp = bar_data.get('timestamp', datetime.now())
        
        bar = BarData(
            symbol=symbol,
            timestamp=timestamp,
            open=float(bar_data.get('open', 0)),
            high=float(bar_data.get('high', 0)),
            low=float(bar_data.get('low', 0)),
            close=float(bar_data.get('close', 0)),
            volume=int(bar_data.get('volume', 0))
        )
        
        self.cache.add_bar(symbol, bar)
        return bar
    
    def get_candle_data(self, symbol: str, bars: int = 100) -> Dict:
        """
        Get candle data for a symbol.
        
        Args:
            symbol: Stock symbol
            bars: Number of bars to return
            
        Returns:
            Dictionary with candle data
        """
        cached_bars = self.cache.get_bars(symbol, bars)
        
        if not cached_bars:
            return {}
        
        return {
            'bars': cached_bars,
            'latest_bar': cached_bars[-1],
            'trend': self.data_processor.detect_trend(cached_bars),
            'volatility': self.data_processor.calculate_volatility(cached_bars),
            'atr': self.data_processor.calculate_atr(cached_bars),
            'vwap': self.data_processor.calculate_vwap(cached_bars),
            'support_resistance': self.data_processor.detect_support_resistance(cached_bars)
        }
