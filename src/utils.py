"""Utility Functions for Binance Trading Bot"""

import logging
import hashlib
import hmac
import time
import json
from datetime import datetime
from typing import Dict, Any, Optional
import re

class BotLogger:
    """Custom logger for structured bot logging"""
    
    def __init__(self, log_file: str = "bot.log"):
        self.log_file = log_file
        self.logger = self._setup_logger()
    
    def _setup_logger(self) -> logging.Logger:
        """Setup structured logging"""
        logger = logging.getLogger("BinanceBot")
        logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # File handler
        fh = logging.FileHandler(self.log_file)
        fh.setLevel(logging.DEBUG)
        
        # Console handler
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        fh.setFormatter(formatter)
        ch.setFormatter(formatter)
        
        logger.addHandler(fh)
        logger.addHandler(ch)
        
        return logger
    
    def log_order(self, order_type: str, symbol: str, side: str, qty: float, 
                  price: Optional[float], status: str, order_id: str = "", **kwargs):
        """Log order execution"""
        extra_info = " | ".join([f"{k}: {v}" for k, v in kwargs.items()])
        msg = f"{symbol} | {order_type} {side} | Qty: {qty} | Price: {price} | Status: {status}"
        if order_id:
            msg += f" | OrderID: {order_id}"
        if extra_info:
            msg += f" | {extra_info}"
        self.logger.info(msg)
    
    def log_error(self, symbol: str, message: str, exception: Optional[Exception] = None):
        """Log errors"""
        self.logger.error(f"{symbol} | {message}")
        if exception:
            self.logger.exception(exception)
    
    def log_warning(self, message: str):
        """Log warnings"""
        self.logger.warning(message)
    
    def log_info(self, message: str):
        """Log info"""
        self.logger.info(message)

def validate_symbol(symbol: str) -> bool:
    """Validate Binance futures symbol format"""
    pattern = r'^[A-Z]{2,}USDT$'
    if not re.match(pattern, symbol.upper()):
        raise ValueError(f"❌ Invalid symbol: {symbol}. Must be format like BTCUSDT, ETHUSDT")
    return True

def validate_quantity(quantity: float, min_qty: float = 0.001, max_qty: float = 1000) -> bool:
    """Validate order quantity"""
    if quantity <= 0:
        raise ValueError(f"❌ Quantity must be positive, got {quantity}")
    if quantity < min_qty:
        raise ValueError(f"❌ Quantity {quantity} below minimum {min_qty}")
    if quantity > max_qty:
        raise ValueError(f"❌ Quantity {quantity} exceeds maximum {max_qty}")
    return True

def validate_price(price: float, current_price: float, tolerance_percent: float = 10) -> bool:
    """Validate limit order price"""
    if price <= 0:
        raise ValueError(f"❌ Price must be positive, got {price}")
    
    lower_bound = current_price * (1 - tolerance_percent / 100)
    upper_bound = current_price * (1 + tolerance_percent / 100)
    
    if price < lower_bound or price > upper_bound:
        raise ValueError(
            f"❌ Price {price} outside acceptable range [{lower_bound:.2f}, {upper_bound:.2f}] "
            f"(±{tolerance_percent}% of current price {current_price:.2f})"
        )
    return True

def validate_side(side: str) -> str:
    """Validate and normalize BUY/SELL side"""
    side = side.upper()
    if side not in ["BUY", "SELL"]:
        raise ValueError(f"❌ Invalid side: {side}. Must be BUY or SELL")
    return side

def create_signature(query_string: str, secret: str) -> str:
    """Create HMAC SHA256 signature for Binance API"""
    return hmac.new(
        secret.encode('utf-8'),
        query_string.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()

def get_timestamp() -> int:
    """Get current timestamp in milliseconds"""
    return int(time.time() * 1000)

class InputValidator:
    """Comprehensive input validation for orders"""
    
    @staticmethod
    def validate_market_order(symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """Validate market order parameters"""
        errors = []
        
        try:
            validate_symbol(symbol)
        except ValueError as e:
            errors.append(str(e))
        
        try:
            side = validate_side(side)
        except ValueError as e:
            errors.append(str(e))
        
        try:
            validate_quantity(quantity)
        except ValueError as e:
            errors.append(str(e))
        
        if errors:
            raise ValueError("\n".join(errors))
        
        return {"symbol": symbol.upper(), "side": side, "quantity": quantity}
    
    @staticmethod
    def validate_limit_order(symbol: str, side: str, quantity: float, 
                           price: float, current_price: float) -> Dict[str, Any]:
        """Validate limit order parameters"""
        errors = []
        
        try:
            validate_symbol(symbol)
        except ValueError as e:
            errors.append(str(e))
        
        try:
            side = validate_side(side)
        except ValueError as e:
            errors.append(str(e))
        
        try:
            validate_quantity(quantity)
        except ValueError as e:
            errors.append(str(e))
        
        try:
            validate_price(price, current_price)
        except ValueError as e:
            errors.append(str(e))
        
        if errors:
            raise ValueError("\n".join(errors))
        
        return {
            "symbol": symbol.upper(),
            "side": side,
            "quantity": quantity,
            "price": price
        }