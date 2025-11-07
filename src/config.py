"""Configuration Management for Binance Trading Bot"""

import os
from dotenv import load_dotenv
from typing import Dict, Any

load_dotenv()

class BotConfig:
    """Central configuration for the trading bot"""
    
    # API Configuration
    BINANCE_API_KEY: str = os.getenv("BINANCE_API_KEY", "")
    BINANCE_API_SECRET: str = os.getenv("BINANCE_API_SECRET", "")
    
    # Trading Configuration
    TESTNET_MODE: bool = os.getenv("TESTNET_MODE", "True").lower() == "true"
    DRY_RUN: bool = os.getenv("DRY_RUN", "False").lower() == "true"
    
    # Safety Limits
    MAX_ORDER_VALUE: float = float(os.getenv("MAX_ORDER_VALUE", "1000"))
    MAX_POSITION_SIZE: float = float(os.getenv("MAX_POSITION_SIZE", "10"))
    
    # Logging
    LOG_FILE: str = os.getenv("LOG_FILE", "bot.log")
    
    # API Endpoints
    TESTNET_FUTURES_URL = "https://testnet.binancefuture.com"
    MAINNET_FUTURES_URL = "https://fapi.binance.com"
    
    @classmethod
    def get_base_url(cls) -> str:
        """Get appropriate Binance Futures URL based on mode"""
        return cls.TESTNET_FUTURES_URL if cls.TESTNET_MODE else cls.MAINNET_FUTURES_URL
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate critical configuration"""
        if not cls.BINANCE_API_KEY or not cls.BINANCE_API_SECRET:
            raise ValueError("❌ API credentials not configured. Check .env file")
        if cls.MAX_ORDER_VALUE <= 0 or cls.MAX_POSITION_SIZE <= 0:
            raise ValueError("❌ Safety limits must be positive")
        return True
    
    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "testnet_mode": cls.TESTNET_MODE,
            "dry_run": cls.DRY_RUN,
            "max_order_value": cls.MAX_ORDER_VALUE,
            "max_position_size": cls.MAX_POSITION_SIZE
        }