"""Stop-Limit Order Implementation"""

import sys
import json
import time
from typing import Dict, Any
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class StopLimitOrderExecutor:
    """Execute stop-limit orders on Binance Futures"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.dry_run = BotConfig.DRY_RUN
    
    def place_stop_limit_order(self, symbol: str, side: str, quantity: float,
                              stop_price: float, limit_price: float) -> Dict[str, Any]:
        """
        Place a stop-limit order
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
            stop_price: Trigger price
            limit_price: Execution price (limit)
        
        Returns:
            Order response dictionary
        """
        try:
            # Validate inputs
            validated = InputValidator.validate_market_order(symbol, side, quantity)
            
            if stop_price <= 0 or limit_price <= 0:
                raise ValueError("❌ Stop and limit prices must be positive")
            
            if self.dry_run:
                self.logger.log_order(
                    "STOP_LIMIT", symbol, side, quantity, limit_price,
                    "DRY_RUN", order_id="SIM-003",
                    stop_price=stop_price
                )
                return {
                    "orderId": "SIM-003",
                    "symbol": symbol,
                    "side": side,
                    "quantity": quantity,
                    "stopPrice": stop_price,
                    "limitPrice": limit_price,
                    "status": "NEW",
                    "type": "STOP_LIMIT"
                }
            
            # Prepare order
            params = {
                "symbol": symbol,
                "side": side,
                "type": "STOP_LIMIT",
                "timeInForce": "GTC",
                "quantity": quantity,
                "price": limit_price,
                "stopPrice": stop_price,
                "timestamp": get_timestamp()
            }
            
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            signature = create_signature(query_string, self.api_secret)
            params["signature"] = signature
            
            headers = {"X-MBX-APIKEY": self.api_key}
            url = f"{self.base_url}/fapi/v1/order"
            
            response = requests.post(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            order_data = response.json()
            
            self.logger.log_order(
                "STOP_LIMIT", symbol, side, quantity, limit_price,
                order_data.get("status", "UNKNOWN"),
                order_id=str(order_data.get("orderId", "")),
                stop_price=stop_price
            )
            
            return order_data
        
        except Exception as e:
            self.logger.log_error(symbol, f"Stop-Limit error: {str(e)}", e)
            raise

def main():
    """CLI interface for stop-limit orders"""
    if len(sys.argv) < 6:
        print("Usage: python stop_limit.py <SYMBOL> <BUY|SELL> <QUANTITY> <STOP_PRICE> <LIMIT_PRICE>")
        print("Example: python stop_limit.py BTCUSDT BUY 0.01 40000 40500")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = float(sys.argv[3])
    stop_price = float(sys.argv[4])
    limit_price = float(sys.argv[5])
    
    try:
        executor = StopLimitOrderExecutor()
        result = executor.place_stop_limit_order(symbol, side, quantity, stop_price, limit_price)
        print(f"\n✅ Stop-Limit Order Placed Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()