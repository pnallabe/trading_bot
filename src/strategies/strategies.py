"""
Trading Strategies Module

Implements various trading strategies based on technical indicators.
"""

import logging
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum
from dataclasses import dataclass

from src.indicators.indicators import TechnicalIndicators, IndicatorAnalyzer


logger = logging.getLogger("TradingBot.Strategies")


class SignalType(Enum):
    """Signal types."""
    BUY = 1
    SELL = -1
    HOLD = 0


@dataclass
class Signal:
    """Represents a trading signal."""
    symbol: str
    signal_type: SignalType
    strength: float  # 0.0 to 1.0
    timestamp: datetime
    indicators: Dict[str, float]
    reason: str


class BaseStrategy(ABC):
    """
    Base class for trading strategies.
    All strategies should inherit from this class.
    """
    
    def __init__(self, name: str, symbols: List[str]):
        """
        Initialize strategy.
        
        Args:
            name: Strategy name
            symbols: List of symbols to trade
        """
        self.name = name
        self.symbols = symbols
        self.logger = logging.getLogger(f"TradingBot.Strategies.{name}")
        self.indicator_data: Dict[str, Dict] = {symbol: {} for symbol in symbols}
    
    @abstractmethod
    def analyze(self, symbol: str, price_data: Dict) -> Optional[Signal]:
        """
        Analyze symbol and generate signal.
        
        Args:
            symbol: Stock symbol
            price_data: Dictionary with price data (close, high, low, volume, etc.)
            
        Returns:
            Signal object or None
        """
        pass
    
    def on_bar_update(self, symbol: str, bar_data: Dict) -> None:
        """
        Called when new bar data arrives.
        
        Args:
            symbol: Stock symbol
            bar_data: Bar data dictionary
        """
        pass
    
    def on_trade_fill(self, order_id: int, symbol: str, quantity: int, 
                     price: float) -> None:
        """
        Called when a trade is filled.
        
        Args:
            order_id: Order ID
            symbol: Stock symbol
            quantity: Quantity filled
            price: Fill price
        """
        pass


class MACDRSICrossoverStrategy(BaseStrategy):
    """
    MACD-RSI Crossover Strategy.
    
    Generates signals based on:
    - MACD crossover (fast EMA crosses slow EMA)
    - RSI confirmation (not overbought/oversold)
    - Bollinger Bands for trend confirmation
    """
    
    def __init__(self, symbols: List[str], ema_fast: int = 12, ema_slow: int = 26,
                 macd_signal: int = 9, rsi_period: int = 14,
                 bollinger_period: int = 20):
        """Initialize MACD-RSI Crossover Strategy."""
        super().__init__("MACD_RSI_Crossover", symbols)
        
        self.ema_fast = ema_fast
        self.ema_slow = ema_slow
        self.macd_signal = macd_signal
        self.rsi_period = rsi_period
        self.bollinger_period = bollinger_period
        
        # Keep price history for indicators
        self.price_history: Dict[str, List[float]] = {symbol: [] for symbol in symbols}
        self.high_history: Dict[str, List[float]] = {symbol: [] for symbol in symbols}
        self.low_history: Dict[str, List[float]] = {symbol: [] for symbol in symbols}
    
    def analyze(self, symbol: str, price_data: Dict) -> Optional[Signal]:
        """
        Analyze using MACD and RSI.
        
        Args:
            symbol: Stock symbol
            price_data: Price data with 'close', 'high', 'low' keys
            
        Returns:
            Signal or None
        """
        close_price = price_data.get('close', 0)
        
        if close_price <= 0:
            return None
        
        # Update price history
        self.price_history[symbol].append(close_price)
        self.high_history[symbol].append(price_data.get('high', close_price))
        self.low_history[symbol].append(price_data.get('low', close_price))
        
        # Keep only last 100 bars
        max_history = 100
        if len(self.price_history[symbol]) > max_history:
            self.price_history[symbol] = self.price_history[symbol][-max_history:]
            self.high_history[symbol] = self.high_history[symbol][-max_history:]
            self.low_history[symbol] = self.low_history[symbol][-max_history:]
        
        # Need minimum data
        if len(self.price_history[symbol]) < self.ema_slow + 10:
            return None
        
        prices = self.price_history[symbol]
        
        # Calculate indicators
        macd_line, signal_line, histogram = TechnicalIndicators.macd(
            prices, self.ema_fast, self.ema_slow, self.macd_signal
        )
        
        rsi = TechnicalIndicators.rsi(prices, self.rsi_period)
        
        upper_bb, middle_bb, lower_bb = TechnicalIndicators.bollinger_bands(
            prices, self.bollinger_period
        )
        
        ema_fast = TechnicalIndicators.calculate_ema(prices, self.ema_fast)
        ema_slow = TechnicalIndicators.calculate_ema(prices, self.ema_slow)
        
        # Store current indicators
        self.indicator_data[symbol] = {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram,
            'rsi': rsi,
            'ema_fast': ema_fast,
            'ema_slow': ema_slow,
            'bb_upper': upper_bb,
            'bb_middle': middle_bb,
            'bb_lower': lower_bb
        }
        
        # Generate signals
        signal_type = SignalType.HOLD
        strength = 0.0
        reason = ""
        
        # MACD signal
        prev_prices = prices[-2] if len(prices) >= 2 else close_price
        if len(prices) >= self.ema_slow * 2:
            prev_macd, prev_signal, _ = TechnicalIndicators.macd(
                prices[:-1], self.ema_fast, self.ema_slow, self.macd_signal
            )
            macd_signal = IndicatorAnalyzer.macd_signal(macd_line, signal_line, 
                                                        prev_macd, prev_signal)
        else:
            macd_signal = 0
        
        # RSI signal
        rsi_signal = IndicatorAnalyzer.rsi_signal(rsi, overbought=70, oversold=30)
        
        # EMA signal
        ema_signal = IndicatorAnalyzer.ema_crossover_signal(ema_fast, ema_slow)
        
        # Combine signals
        signals = {
            'macd': macd_signal,
            'rsi': rsi_signal,
            'ema': ema_signal
        }
        
        combined = IndicatorAnalyzer.combined_signal(signals)
        
        if combined > 0:
            signal_type = SignalType.BUY
            strength = min(0.5 + (abs(histogram) / abs(macd_line + 0.001)) * 0.5, 1.0)
            reason = f"MACD crossover, RSI={rsi:.1f}, EMA trend up"
        elif combined < 0:
            signal_type = SignalType.SELL
            strength = min(0.5 + (abs(histogram) / abs(macd_line + 0.001)) * 0.5, 1.0)
            reason = f"MACD crossover, RSI={rsi:.1f}, EMA trend down"
        
        if signal_type != SignalType.HOLD:
            return Signal(
                symbol=symbol,
                signal_type=signal_type,
                strength=strength,
                timestamp=datetime.now(),
                indicators=self.indicator_data[symbol],
                reason=reason
            )
        
        return None


class BollingerBandsBreakoutStrategy(BaseStrategy):
    """
    Bollinger Bands Breakout Strategy.
    
    Generates signals when price breaks above/below Bollinger Bands
    combined with RSI confirmation.
    """
    
    def __init__(self, symbols: List[str], bollinger_period: int = 20,
                 bollinger_std: float = 2.0, rsi_period: int = 14):
        """Initialize Bollinger Bands Breakout Strategy."""
        super().__init__("Bollinger_Bands_Breakout", symbols)
        
        self.bollinger_period = bollinger_period
        self.bollinger_std = bollinger_std
        self.rsi_period = rsi_period
        
        self.price_history: Dict[str, List[float]] = {symbol: [] for symbol in symbols}
    
    def analyze(self, symbol: str, price_data: Dict) -> Optional[Signal]:
        """Analyze using Bollinger Bands breakout."""
        close_price = price_data.get('close', 0)
        
        if close_price <= 0:
            return None
        
        self.price_history[symbol].append(close_price)
        
        # Keep only last 100 bars
        max_history = 100
        if len(self.price_history[symbol]) > max_history:
            self.price_history[symbol] = self.price_history[symbol][-max_history:]
        
        if len(self.price_history[symbol]) < self.bollinger_period + 5:
            return None
        
        prices = self.price_history[symbol]
        
        # Calculate indicators
        upper_bb, middle_bb, lower_bb = TechnicalIndicators.bollinger_bands(
            prices, self.bollinger_period, self.bollinger_std
        )
        
        rsi = TechnicalIndicators.rsi(prices, self.rsi_period)
        
        self.indicator_data[symbol] = {
            'bb_upper': upper_bb,
            'bb_middle': middle_bb,
            'bb_lower': lower_bb,
            'rsi': rsi
        }
        
        # Generate signals
        signal_type = SignalType.HOLD
        strength = 0.0
        reason = ""
        
        # Check for breakout
        bb_signal = IndicatorAnalyzer.bollinger_bands_signal(
            close_price, upper_bb, middle_bb, lower_bb
        )
        
        if bb_signal > 0 and rsi < 70:
            signal_type = SignalType.BUY
            strength = (lower_bb - close_price) / (upper_bb - lower_bb + 0.001)
            strength = min(abs(strength), 1.0)
            reason = f"BB breakout below lower band, RSI={rsi:.1f}"
        elif bb_signal < 0 and rsi > 30:
            signal_type = SignalType.SELL
            strength = (close_price - upper_bb) / (upper_bb - lower_bb + 0.001)
            strength = min(abs(strength), 1.0)
            reason = f"BB breakout above upper band, RSI={rsi:.1f}"
        
        if signal_type != SignalType.HOLD:
            return Signal(
                symbol=symbol,
                signal_type=signal_type,
                strength=strength,
                timestamp=datetime.now(),
                indicators=self.indicator_data[symbol],
                reason=reason
            )
        
        return None


class EMAMomentumStrategy(BaseStrategy):
    """
    EMA Momentum Strategy.
    
    Generates signals based on EMA crossovers and momentum indicators.
    """
    
    def __init__(self, symbols: List[str], ema_fast: int = 12, 
                 ema_slow: int = 26, ema_signal: int = 9):
        """Initialize EMA Momentum Strategy."""
        super().__init__("EMA_Momentum", symbols)
        
        self.ema_fast = ema_fast
        self.ema_slow = ema_slow
        self.ema_signal = ema_signal
        
        self.price_history: Dict[str, List[float]] = {symbol: [] for symbol in symbols}
    
    def analyze(self, symbol: str, price_data: Dict) -> Optional[Signal]:
        """Analyze using EMA momentum."""
        close_price = price_data.get('close', 0)
        
        if close_price <= 0:
            return None
        
        self.price_history[symbol].append(close_price)
        
        max_history = 100
        if len(self.price_history[symbol]) > max_history:
            self.price_history[symbol] = self.price_history[symbol][-max_history:]
        
        if len(self.price_history[symbol]) < self.ema_slow + 10:
            return None
        
        prices = self.price_history[symbol]
        
        # Calculate EMAs
        ema_fast = TechnicalIndicators.calculate_ema(prices, self.ema_fast)
        ema_slow = TechnicalIndicators.calculate_ema(prices, self.ema_slow)
        
        # Momentum (ROC)
        momentum = (prices[-1] - prices[-20]) / prices[-20] if len(prices) >= 20 else 0
        
        self.indicator_data[symbol] = {
            'ema_fast': ema_fast,
            'ema_slow': ema_slow,
            'momentum': momentum
        }
        
        signal_type = SignalType.HOLD
        strength = 0.0
        reason = ""
        
        # EMA crossover with momentum confirmation
        if len(prices) >= self.ema_slow * 2:
            prev_prices = prices[:-1]
            prev_ema_fast = TechnicalIndicators.calculate_ema(prev_prices, self.ema_fast)
            prev_ema_slow = TechnicalIndicators.calculate_ema(prev_prices, self.ema_slow)
            
            ema_signal = IndicatorAnalyzer.ema_crossover_signal(
                ema_fast, ema_slow, prev_ema_fast, prev_ema_slow
            )
        else:
            ema_signal = 0
        
        if ema_signal > 0 and momentum > 0.01:
            signal_type = SignalType.BUY
            strength = min(abs(momentum) * 10, 1.0)
            reason = f"EMA crossover, Momentum={momentum:.3f}"
        elif ema_signal < 0 and momentum < -0.01:
            signal_type = SignalType.SELL
            strength = min(abs(momentum) * 10, 1.0)
            reason = f"EMA crossover, Momentum={momentum:.3f}"
        
        if signal_type != SignalType.HOLD:
            return Signal(
                symbol=symbol,
                signal_type=signal_type,
                strength=strength,
                timestamp=datetime.now(),
                indicators=self.indicator_data[symbol],
                reason=reason
            )
        
        return None
