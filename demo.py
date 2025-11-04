#!/usr/bin/env python3
"""
Demo Script - Trading System Proof of Concept

This demonstrates the core functionality of the trading system:
- Portfolio management
- Technical indicators calculation
- Strategy signal generation
- Performance tracking
"""

import sys
from datetime import datetime, timedelta
from src.portfolio.portfolio import PortfolioManager
from src.indicators.indicators import TechnicalIndicators, IndicatorAnalyzer
from src.strategies.strategies import (
    MACDRSICrossoverStrategy,
    BollingerBandsBreakoutStrategy,
    EMAMomentumStrategy
)
from src.utils import setup_logging, format_currency, format_percent


def main():
    """Run demo of trading system components."""
    
    # Setup logging
    logger = setup_logging("INFO", "logs/demo.log")
    logger.info("Starting Trading System Demo...")
    
    print("\n" + "="*70)
    print("TRADING SYSTEM PROOF OF CONCEPT DEMO")
    print("="*70 + "\n")
    
    # ==================== PORTFOLIO MANAGEMENT ====================
    print("1. PORTFOLIO MANAGEMENT")
    print("-" * 70)
    
    portfolio = PortfolioManager(
        initial_capital=100000,
        max_position_size=0.05,
        max_portfolio_risk=0.02,
        max_drawdown=0.10
    )
    
    print(f"Initial Capital: {format_currency(portfolio.initial_capital)}")
    print(f"Max Position Size: {format_percent(portfolio.max_position_size)}")
    print(f"Max Portfolio Risk: {format_percent(portfolio.max_portfolio_risk)}")
    print()
    
    # Add positions
    portfolio.add_position("AAPL", 100, 150.00)
    portfolio.add_position("MSFT", 50, 300.00)
    
    print("Added Positions:")
    print(f"  - 100 AAPL @ $150.00")
    print(f"  - 50 MSFT @ $300.00")
    print()
    
    # Update prices
    portfolio.update_price("AAPL", 152.50)
    portfolio.update_price("MSFT", 305.00)
    
    # Check portfolio status
    portfolio.update_equity_history()
    print("Current Portfolio Status:")
    print(f"  Total Equity: {format_currency(portfolio.total_equity)}")
    print(f"  Cash: {format_currency(portfolio.current_cash)}")
    print(f"  Positions Value: {format_currency(portfolio.positions_value)}")
    print(f"  Unrealized P&L: {format_currency(portfolio.positions['AAPL'].unrealized_pnl + portfolio.positions['MSFT'].unrealized_pnl)}")
    print()
    
    # ==================== TECHNICAL INDICATORS ====================
    print("\n2. TECHNICAL INDICATORS")
    print("-" * 70)
    
    # Generate sample price data
    import math
    prices = []
    for i in range(100):
        price = 100 + 10 * math.sin(i / 10) + i * 0.1
        prices.append(price)
    
    print("Calculated indicators for 100 price bars:")
    print()
    
    # EMA
    ema12 = TechnicalIndicators.calculate_ema(prices, 12)
    ema26 = TechnicalIndicators.calculate_ema(prices, 26)
    print(f"EMA(12): {ema12:.2f}")
    print(f"EMA(26): {ema26:.2f}")
    
    # MACD
    macd_line, signal_line, histogram = TechnicalIndicators.macd(prices)
    print(f"MACD Line: {macd_line:.4f}")
    print(f"Signal Line: {signal_line:.4f}")
    print(f"Histogram: {histogram:.4f}")
    print()
    
    # RSI
    rsi = TechnicalIndicators.rsi(prices, 14)
    print(f"RSI(14): {rsi:.2f}")
    print()
    
    # Bollinger Bands
    upper_bb, middle_bb, lower_bb = TechnicalIndicators.bollinger_bands(prices, 20, 2.0)
    print(f"Bollinger Bands:")
    print(f"  Upper: {upper_bb:.2f}")
    print(f"  Middle: {middle_bb:.2f}")
    print(f"  Lower: {lower_bb:.2f}")
    print()
    
    # ==================== SIGNAL GENERATION ====================
    print("\n3. INDICATOR SIGNAL ANALYSIS")
    print("-" * 70)
    
    # MACD Signal
    if len(prices) >= 52:
        prev_prices = prices[:-1]
        prev_macd, prev_signal, _ = TechnicalIndicators.macd(prev_prices)
        macd_signal = IndicatorAnalyzer.macd_signal(macd_line, signal_line, 
                                                   prev_macd, prev_signal)
        signal_name = "BUY" if macd_signal > 0 else "SELL" if macd_signal < 0 else "HOLD"
        print(f"MACD Signal: {signal_name}")
    
    # RSI Signal
    rsi_signal = IndicatorAnalyzer.rsi_signal(rsi)
    signal_name = "BUY" if rsi_signal > 0 else "SELL" if rsi_signal < 0 else "HOLD"
    print(f"RSI Signal: {signal_name}")
    
    # Bollinger Bands Signal
    current_price = prices[-1]
    bb_signal = IndicatorAnalyzer.bollinger_bands_signal(
        current_price, upper_bb, middle_bb, lower_bb
    )
    signal_name = "BUY" if bb_signal > 0 else "SELL" if bb_signal < 0 else "HOLD"
    print(f"Bollinger Bands Signal: {signal_name}")
    print()
    
    # ==================== STRATEGY TESTING ====================
    print("\n4. STRATEGY TESTING")
    print("-" * 70)
    
    symbols = ["AAPL", "MSFT", "GOOGL", "TSLA", "AMZN"]
    
    # Initialize strategies
    macd_rsi_strategy = MACDRSICrossoverStrategy(symbols)
    bb_strategy = BollingerBandsBreakoutStrategy(symbols)
    ema_strategy = EMAMomentumStrategy(symbols)
    
    print(f"Initialized strategies for {len(symbols)} symbols:")
    print(f"  - MACD-RSI Crossover Strategy")
    print(f"  - Bollinger Bands Breakout Strategy")
    print(f"  - EMA Momentum Strategy")
    print()
    
    # Test signals on sample data
    print("Generating test signals on sample data:")
    price_data = {
        'close': current_price,
        'high': current_price + 2,
        'low': current_price - 2
    }
    
    for symbol in symbols[:2]:  # Test first 2 symbols
        print(f"\n  {symbol}:")
        
        signal = macd_rsi_strategy.analyze(symbol, price_data)
        if signal:
            print(f"    MACD-RSI: {signal.signal_type.name} (strength: {signal.strength:.2f})")
        
        signal = bb_strategy.analyze(symbol, price_data)
        if signal:
            print(f"    Bollinger: {signal.signal_type.name} (strength: {signal.strength:.2f})")
        
        signal = ema_strategy.analyze(symbol, price_data)
        if signal:
            print(f"    EMA: {signal.signal_type.name} (strength: {signal.strength:.2f})")
    
    print()
    
    # ==================== TRADE EXECUTION ====================
    print("\n5. TRADE EXECUTION SIMULATION")
    print("-" * 70)
    
    # Simulate some trades
    print("Simulating trade execution:")
    print()
    
    # Buy NVDA
    can_open, reason = portfolio.can_open_position("NVDA", 20, 400)
    if can_open:
        portfolio.add_position("NVDA", 20, 400)
        portfolio.current_cash -= 20 * 400
        print(f"✓ BUY executed: 20 NVDA @ $400.00")
    else:
        print(f"✗ BUY failed: {reason}")
    
    # Close AAPL position
    trade = portfolio.close_position("AAPL", 155.00)
    if trade:
        print(f"✓ SELL executed: 100 AAPL @ $155.00 (P&L: {format_currency(trade.pnl)})")
    
    portfolio.update_equity_history()
    print()
    
    # ==================== PERFORMANCE METRICS ====================
    print("\n6. PERFORMANCE METRICS")
    print("-" * 70)
    
    # Simulate more trades for metrics
    portfolio.close_position("MSFT", 310.00)
    portfolio.close_position("NVDA", 395.00)
    
    portfolio.update_equity_history()
    metrics = portfolio.calculate_metrics()
    
    print("Portfolio Performance:")
    print(f"  Total Trades: {metrics['total_trades']}")
    print(f"  Winning Trades: {metrics['winning_trades']}")
    print(f"  Losing Trades: {metrics['losing_trades']}")
    print(f"  Win Rate: {format_percent(metrics['win_rate'])}")
    print(f"  Total P&L: {format_currency(metrics['total_pnl'])}")
    print(f"  Avg Win: {format_currency(metrics['avg_win'])}")
    print(f"  Avg Loss: {format_currency(metrics['avg_loss'])}")
    print(f"  Profit Factor: {metrics['profit_factor']:.2f}")
    print(f"  Return: {format_percent(metrics['return_percent'])}")
    print(f"  Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(f"  Max Drawdown: {format_percent(metrics['max_drawdown'])}")
    print()
    
    # ==================== POSITION SUMMARY ====================
    print("\n7. POSITION SUMMARY")
    print("-" * 70)
    
    positions = portfolio.get_position_summary()
    if positions:
        print("Open Positions:")
        for symbol, details in positions.items():
            print(f"\n  {symbol}:")
            print(f"    Quantity: {details['quantity']}")
            print(f"    Entry Price: ${details['entry_price']:.2f}")
            print(f"    Current Price: ${details['current_price']:.2f}")
            print(f"    Position Value: {format_currency(details['position_value'])}")
            print(f"    Unrealized P&L: {format_currency(details['unrealized_pnl'])}")
            print(f"    Unrealized P&L %: {format_percent(details['unrealized_pnl_percent'])}")
    else:
        print("No open positions")
    
    print()
    
    # ==================== FINAL SUMMARY ====================
    print("\n8. FINAL PORTFOLIO SUMMARY")
    print("="*70)
    
    print(f"Current Equity: {format_currency(portfolio.total_equity)}")
    print(f"Initial Capital: {format_currency(portfolio.initial_capital)}")
    print(f"Total Return: {format_percent((portfolio.total_equity - portfolio.initial_capital) / portfolio.initial_capital)}")
    print(f"Cash: {format_currency(portfolio.current_cash)}")
    print(f"Positions Value: {format_currency(portfolio.positions_value)}")
    
    print("\n" + "="*70)
    print("Demo completed successfully!")
    print("="*70 + "\n")
    
    logger.info("Demo completed successfully")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\nError: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
