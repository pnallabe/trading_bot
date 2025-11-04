"""
Technical Indicators Module

Implements common technical analysis indicators:
- EMA (Exponential Moving Average)
- MACD (Moving Average Convergence Divergence)
- RSI (Relative Strength Index)
- Bollinger Bands
"""

import numpy as np
from typing import Tuple, List, Dict, Optional
from collections import deque
import logging


logger = logging.getLogger("TradingBot.Indicators")


class TechnicalIndicators:
    """Calculates technical indicators for trading analysis."""
    
    def __init__(self, max_history: int = 500):
        """
        Initialize technical indicators.
        
        Args:
            max_history: Maximum history to keep for calculations
        """
        self.max_history = max_history
        self.price_history = deque(maxlen=max_history)
        self.ema_fast_history = deque(maxlen=max_history)
        self.ema_slow_history = deque(maxlen=max_history)
        self.rsi_history = deque(maxlen=max_history)
    
    @staticmethod
    def ema(prices: List[float], period: int) -> float:
        """
        Calculate Exponential Moving Average.
        
        Args:
            prices: List of prices
            period: EMA period
            
        Returns:
            EMA value
        """
        if len(prices) < period:
            # Not enough data, use SMA
            return np.mean(prices[-period:]) if len(prices) > 0 else 0.0
        
        prices = np.array(prices[-period:])
        return float(np.mean(prices))  # Simplified - use full calculation in production
    
    @staticmethod
    def calculate_ema(prices: List[float], period: int) -> float:
        """
        Calculate EMA using the proper exponential smoothing formula.
        
        Args:
            prices: List of prices
            period: EMA period
            
        Returns:
            EMA value
        """
        if len(prices) < period:
            return np.mean(prices) if prices else 0.0
        
        prices = np.array(prices)
        multiplier = 2.0 / (period + 1)
        
        # Start with SMA
        sma = np.mean(prices[-period:])
        ema = sma
        
        # Apply EMA formula for remaining values
        for price in prices[-period+1:]:
            ema = (price * multiplier) + (ema * (1 - multiplier))
        
        return float(ema)
    
    @staticmethod
    def macd(prices: List[float], fast_period: int = 12, 
             slow_period: int = 26, signal_period: int = 9) -> Tuple[float, float, float]:
        """
        Calculate MACD (Moving Average Convergence Divergence).
        
        Args:
            prices: List of prices
            fast_period: Fast EMA period
            slow_period: Slow EMA period
            signal_period: Signal line EMA period
            
        Returns:
            Tuple of (macd_line, signal_line, histogram)
        """
        if len(prices) < slow_period:
            return 0.0, 0.0, 0.0
        
        prices = np.array(prices)
        
        # Calculate EMAs
        ema_fast = TechnicalIndicators.calculate_ema(list(prices), fast_period)
        ema_slow = TechnicalIndicators.calculate_ema(list(prices), slow_period)
        
        # MACD line
        macd_line = ema_fast - ema_slow
        
        # Signal line (EMA of MACD)
        # For simplicity, use recent MACD values
        recent_prices = list(prices[-slow_period:])
        macd_values = []
        for i in range(len(recent_prices) - slow_period + 1):
            ema_f = TechnicalIndicators.calculate_ema(recent_prices[:i+slow_period], fast_period)
            ema_s = TechnicalIndicators.calculate_ema(recent_prices[:i+slow_period], slow_period)
            macd_values.append(ema_f - ema_s)
        
        signal_line = TechnicalIndicators.calculate_ema(macd_values, signal_period) if macd_values else 0.0
        histogram = macd_line - signal_line
        
        return float(macd_line), float(signal_line), float(histogram)
    
    @staticmethod
    def rsi(prices: List[float], period: int = 14) -> float:
        """
        Calculate Relative Strength Index.
        
        Args:
            prices: List of prices
            period: RSI period
            
        Returns:
            RSI value (0-100)
        """
        if len(prices) < period + 1:
            return 50.0  # Neutral RSI
        
        prices = np.array(prices[-period-1:])
        deltas = np.diff(prices)
        
        # Separate gains and losses
        gains = np.where(deltas > 0, deltas, 0)
        losses = np.where(deltas < 0, -deltas, 0)
        
        # Average gains and losses
        avg_gain = np.mean(gains) if len(gains) > 0 else 0.0
        avg_loss = np.mean(losses) if len(losses) > 0 else 0.0
        
        if avg_loss == 0:
            return 100.0 if avg_gain > 0 else 50.0
        
        rs = avg_gain / avg_loss
        rsi = 100.0 - (100.0 / (1.0 + rs))
        
        return float(rsi)
    
    @staticmethod
    def bollinger_bands(prices: List[float], period: int = 20, 
                       std_dev: float = 2.0) -> Tuple[float, float, float]:
        """
        Calculate Bollinger Bands.
        
        Args:
            prices: List of prices
            period: MA period
            std_dev: Number of standard deviations
            
        Returns:
            Tuple of (upper_band, middle_band, lower_band)
        """
        if len(prices) < period:
            return 0.0, 0.0, 0.0
        
        prices = np.array(prices[-period:])
        
        # Middle band (SMA)
        middle_band = np.mean(prices)
        
        # Standard deviation
        std = np.std(prices)
        
        # Bands
        upper_band = middle_band + (std * std_dev)
        lower_band = middle_band - (std * std_dev)
        
        return float(upper_band), float(middle_band), float(lower_band)
    
    @staticmethod
    def atr(prices: List[float], high_prices: List[float], low_prices: List[float], 
            period: int = 14) -> float:
        """
        Calculate Average True Range.
        
        Args:
            prices: Close prices
            high_prices: High prices
            low_prices: Low prices
            period: ATR period
            
        Returns:
            ATR value
        """
        if len(prices) < period:
            return 0.0
        
        prices = np.array(prices[-period:])
        highs = np.array(high_prices[-period:])
        lows = np.array(low_prices[-period:])
        
        # True range
        tr1 = highs - lows
        tr2 = np.abs(highs - np.roll(prices, 1))
        tr3 = np.abs(lows - np.roll(prices, 1))
        
        true_range = np.maximum(tr1, np.maximum(tr2, tr3))
        atr = np.mean(true_range)
        
        return float(atr)
    
    @staticmethod
    def stochastic(prices: List[float], high_prices: List[float], 
                  low_prices: List[float], period: int = 14, 
                  smooth_period: int = 3) -> Tuple[float, float]:
        """
        Calculate Stochastic Oscillator.
        
        Args:
            prices: Close prices
            high_prices: High prices
            low_prices: Low prices
            period: Period for high/low calculation
            smooth_period: Smoothing period
            
        Returns:
            Tuple of (%K, %D)
        """
        if len(prices) < period:
            return 50.0, 50.0
        
        prices = np.array(prices[-period:])
        highs = np.array(high_prices[-period:])
        lows = np.array(low_prices[-period:])
        
        highest = np.max(highs)
        lowest = np.min(lows)
        
        if highest == lowest:
            return 50.0, 50.0
        
        # %K
        k = 100.0 * (prices[-1] - lowest) / (highest - lowest)
        
        # %D (smoothed %K)
        d = k  # Simplified - use proper smoothing in production
        
        return float(k), float(d)


class IndicatorAnalyzer:
    """Analyzes technical indicators to generate trading signals."""
    
    @staticmethod
    def macd_signal(macd_line: float, signal_line: float, previous_macd: Optional[float] = None,
                   previous_signal: Optional[float] = None) -> int:
        """
        Generate MACD signal.
        
        Args:
            macd_line: Current MACD value
            signal_line: Current signal line value
            previous_macd: Previous MACD value
            previous_signal: Previous signal line value
            
        Returns:
            1 for BUY, -1 for SELL, 0 for HOLD
        """
        # Crossover detection
        if previous_macd is not None and previous_signal is not None:
            # MACD crosses above signal line
            if previous_macd <= previous_signal and macd_line > signal_line:
                return 1  # BUY signal
            # MACD crosses below signal line
            elif previous_macd >= previous_signal and macd_line < signal_line:
                return -1  # SELL signal
        
        return 0  # HOLD
    
    @staticmethod
    def rsi_signal(rsi: float, overbought: float = 70, oversold: float = 30) -> int:
        """
        Generate RSI signal.
        
        Args:
            rsi: RSI value
            overbought: Overbought threshold
            oversold: Oversold threshold
            
        Returns:
            1 for BUY, -1 for SELL, 0 for HOLD
        """
        if rsi < oversold:
            return 1  # BUY (oversold)
        elif rsi > overbought:
            return -1  # SELL (overbought)
        return 0  # HOLD
    
    @staticmethod
    def bollinger_bands_signal(close_price: float, upper_band: float, 
                              middle_band: float, lower_band: float) -> int:
        """
        Generate Bollinger Bands signal.
        
        Args:
            close_price: Current close price
            upper_band: Upper Bollinger Band
            middle_band: Middle Bollinger Band
            lower_band: Lower Bollinger Band
            
        Returns:
            1 for BUY, -1 for SELL, 0 for HOLD
        """
        if close_price < lower_band:
            return 1  # BUY (price below lower band)
        elif close_price > upper_band:
            return -1  # SELL (price above upper band)
        return 0  # HOLD
    
    @staticmethod
    def ema_crossover_signal(ema_fast: float, ema_slow: float, 
                            previous_fast: Optional[float] = None,
                            previous_slow: Optional[float] = None) -> int:
        """
        Generate EMA crossover signal.
        
        Args:
            ema_fast: Current fast EMA
            ema_slow: Current slow EMA
            previous_fast: Previous fast EMA
            previous_slow: Previous slow EMA
            
        Returns:
            1 for BUY, -1 for SELL, 0 for HOLD
        """
        if previous_fast is not None and previous_slow is not None:
            # Fast EMA crosses above slow EMA
            if previous_fast <= previous_slow and ema_fast > ema_slow:
                return 1  # BUY signal
            # Fast EMA crosses below slow EMA
            elif previous_fast >= previous_slow and ema_fast < ema_slow:
                return -1  # SELL signal
        
        return 0  # HOLD
    
    @staticmethod
    def combined_signal(signals: Dict[str, int], weights: Optional[Dict[str, float]] = None) -> int:
        """
        Combine multiple signals with optional weighting.
        
        Args:
            signals: Dictionary of signal name to signal value (1, -1, or 0)
            weights: Optional dictionary of weights for each signal
            
        Returns:
            1 for BUY, -1 for SELL, 0 for HOLD
        """
        if not signals:
            return 0
        
        if weights is None:
            weights = {k: 1.0 for k in signals.keys()}
        
        weighted_signal = 0.0
        total_weight = 0.0
        
        for signal_name, signal_value in signals.items():
            weight = weights.get(signal_name, 1.0)
            weighted_signal += signal_value * weight
            total_weight += abs(weight)
        
        if total_weight == 0:
            return 0
        
        normalized = weighted_signal / total_weight
        
        if normalized > 0.3:
            return 1  # BUY
        elif normalized < -0.3:
            return -1  # SELL
        else:
            return 0  # HOLD
