#!/usr/bin/env python3
"""
Main Entry Point for Trading Bot

Starts the algorithmic trading system with Interactive Brokers API.
"""

import sys
import logging
from datetime import datetime

from src.system import TradingSystem
from src.utils import setup_logging


def main():
    """Main entry point."""
    
    # Setup logging
    logger = setup_logging("INFO", "logs/trading_bot.log")
    
    logger.info("="*70)
    logger.info("TRADING BOT STARTUP")
    logger.info("="*70)
    logger.info(f"Startup Time: {datetime.now().isoformat()}")
    
    try:
        # Create trading system
        logger.info("Initializing Trading System...")
        system = TradingSystem()
        
        # Connect to Interactive Brokers
        logger.info("Connecting to Interactive Brokers...")
        if not system.connect():
            logger.error("Failed to connect to Interactive Brokers")
            logger.error("Ensure TWS/Gateway is running on port 7497 (paper trading)")
            return 1
        
        logger.info("Connected successfully!")
        logger.info("")
        logger.info("System Status:")
        system.print_status()
        
        # Start trading
        logger.info("Starting trading system...")
        system.start()
        
        # This should run until interrupted
        logger.info("Trading system running. Press Ctrl+C to stop.")
        
        while True:
            import time
            time.sleep(1)
    
    except KeyboardInterrupt:
        logger.info("")
        logger.info("Interrupt signal received. Shutting down...")
        try:
            system.disconnect()
            logger.info("System shutdown complete")
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")
        return 0
    
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        try:
            system.disconnect()
        except:
            pass
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
