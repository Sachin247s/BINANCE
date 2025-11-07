"""Limit Order Implementation for Binance Futures"""

import sys
import json
from typing import Dict, Any
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class LimitOrderExecutor:
    """Execute limit orders on Binance Futures"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.testnet_mode = BotConfig.TESTNET_MODE
        self.dry_run = BotConfig.DRY_RUN
    
    def get_current_price(self, symbol: str) -> float:
        """Get current market price for a symbol"""
        try:
            url = f"{self.base_url}/fapi/v1/ticker/price"
            response = requests.get(url, params={"symbol": symbol}, timeout=5)
            response.raise_for_status()
            return float(response.json()["price"])
        except Exception as e:
            self.logger.log_error(symbol, f"Failed to get current price: {str(e)}", e)
            raise
    
    def place_limit_order(self, symbol: str, side: str, quantity: float, 
                         price: float) -> Dict[str, Any]:
        """
        Place a limit order on Binance Futures
        
        Args:
            symbol: Trading pair (e.g., ETHUSDT)
            side: BUY or SELL
            quantity: Order quantity
            price: Limit price
        
        Returns:
            Order response dictionary
        """
        try:
            # Get current price for validation
            current_price = self.get_current_price(symbol)
            
            # Validate inputs
            validated = InputValidator.validate_limit_order(
                symbol, side, quantity, price, current_price
            )
            symbol = validated["symbol"]
            side = validated["side"]
            quantity = validated["quantity"]
            price = validated["price"]
            
            if self.dry_run:
                self.logger.log_order(
                    "LIMIT", symbol, side, quantity, price,
                    "DRY_RUN", order_id="SIM-002"
                )
                return {
                    "orderId": "SIM-002",
                    "symbol": symbol,
                    "side": side,
                    "quantity": quantity,
                    "price": price,
                    "status": "NEW",
                    "type": "LIMIT",
                    "mode": "DRY_RUN"
                }
            
            # Prepare order parameters
            params = {
                "symbol": symbol,
                "side": side,
                "type": "LIMIT",
                "timeInForce": "GTC",
                "quantity": quantity,
                "price": price,
                "timestamp": get_timestamp()
            }
            
            # Create signature
            query_string = "&".join([f"{k}={v}" for k, v in params.items()])
            signature = create_signature(query_string, self.api_secret)
            params["signature"] = signature
            
            # Send request
            headers = {"X-MBX-APIKEY": self.api_key}
            url = f"{self.base_url}/fapi/v1/order"
            
            response = requests.post(url, headers=headers, params=params, timeout=10)
            response.raise_for_status()
            
            order_data = response.json()
            
            # Log successful order
            self.logger.log_order(
                "LIMIT", symbol, side, quantity, price,
                order_data.get("status", "UNKNOWN"),
                order_id=str(order_data.get("orderId", ""))
            )
            
            return order_data
        
        except ValueError as e:
            self.logger.log_error(symbol, str(e))
            raise
        except requests.exceptions.RequestException as e:
            self.logger.log_error(symbol, f"API Error: {str(e)}", e)
            raise
        except Exception as e:
            self.logger.log_error(symbol, f"Unexpected error: {str(e)}", e)
            raise

def main():
    """CLI interface for limit orders"""
    if len(sys.argv) < 5:
        print("Usage: python limit_orders.py <SYMBOL> <BUY|SELL> <QUANTITY> <PRICE>")
        print("Example: python limit_orders.py ETHUSDT SELL 0.5 2500.00")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = float(sys.argv[3])
    price = float(sys.argv[4])
    
    try:
        executor = LimitOrderExecutor()
        result = executor.place_limit_order(symbol, side, quantity, price)
        print(f"\n✅ Order Placed Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()