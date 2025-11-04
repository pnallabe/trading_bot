"""
Utilities module for the trading bot system.
Provides logging, configuration loading, and common helper functions.
"""

import logging
import logging.handlers
import yaml
import os
from pathlib import Path
from typing import Dict, Any
from datetime import datetime


def setup_logging(log_level: str = "INFO", log_file: str = "logs/trading_bot.log") -> logging.Logger:
    """
    Configure and return a logger for the trading bot.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file
        
    Returns:
        Configured logger instance
    """
    # Create logs directory if it doesn't exist
    log_dir = os.path.dirname(log_file)
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    logger = logging.getLogger("TradingBot")
    logger.setLevel(getattr(logging, log_level))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(getattr(logging, log_level))
    
    # File handler with rotation
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=10 * 1024 * 1024,  # 10 MB
        backupCount=5
    )
    file_handler.setLevel(getattr(logging, log_level))
    
    # Formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    console_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    # Add handlers to logger
    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    
    return logger


def load_config(config_path: str = "config/trading_config.yaml") -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Dictionary with configuration
        
    Raises:
        FileNotFoundError: If config file not found
        yaml.YAMLError: If YAML parsing fails
    """
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Configuration file not found: {config_path}")
    
    with open(config_path, 'r') as f:
        config = yaml.safe_load(f)
    
    return config


def load_env_file(env_file: str = ".env") -> Dict[str, str]:
    """
    Load environment variables from .env file.
    
    Args:
        env_file: Path to .env file
        
    Returns:
        Dictionary of environment variables
    """
    env_vars = {}
    if os.path.exists(env_file):
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key.strip()] = value.strip()
    return env_vars


def format_currency(amount: float) -> str:
    """Format amount as currency string."""
    return f"${amount:,.2f}"


def format_percent(value: float, decimals: int = 2) -> str:
    """Format value as percentage string."""
    return f"{value * 100:.{decimals}f}%"


def timestamp_now() -> str:
    """Get current timestamp as formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def calculate_sharpe_ratio(returns: list, risk_free_rate: float = 0.04, periods_per_year: int = 252) -> float:
    """
    Calculate Sharpe Ratio from returns.
    
    Args:
        returns: List of period returns
        risk_free_rate: Annual risk-free rate
        periods_per_year: Number of periods per year (252 for daily returns)
        
    Returns:
        Sharpe ratio value
    """
    import numpy as np
    
    if len(returns) == 0:
        return 0.0
    
    returns = np.array(returns)
    excess_returns = returns - (risk_free_rate / periods_per_year)
    
    if np.std(excess_returns) == 0:
        return 0.0
    
    sharpe = np.mean(excess_returns) / np.std(excess_returns) * np.sqrt(periods_per_year)
    return float(sharpe)


def calculate_max_drawdown(equity_curve: list) -> float:
    """
    Calculate maximum drawdown from equity curve.
    
    Args:
        equity_curve: List of portfolio values over time
        
    Returns:
        Maximum drawdown as percentage
    """
    import numpy as np
    
    if len(equity_curve) == 0:
        return 0.0
    
    equity = np.array(equity_curve)
    cummax = np.maximum.accumulate(equity)
    drawdown = (equity - cummax) / cummax
    
    return float(np.min(drawdown))


def calculate_win_rate(trades: list) -> float:
    """
    Calculate win rate from list of trades.
    
    Args:
        trades: List of trade dictionaries with 'pnl' key
        
    Returns:
        Win rate as percentage (0.0 to 1.0)
    """
    if len(trades) == 0:
        return 0.0
    
    winning_trades = sum(1 for trade in trades if trade.get('pnl', 0) > 0)
    return winning_trades / len(trades)


class SingletonMeta(type):
    """Metaclass for implementing singleton pattern."""
    _instances = {}
    
    def __call__(cls, *args, **kwargs):
        if cls not in cls._instances:
            cls._instances[cls] = super(SingletonMeta, cls).__call__(*args, **kwargs)
        return cls._instances[cls]
