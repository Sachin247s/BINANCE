"""Market Order Implementation for Binance Futures"""

import sys
import json
from typing import Dict, Any, Optional
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class MarketOrderExecutor:
    """Execute market orders on Binance Futures"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.testnet_mode = BotConfig.TESTNET_MODE
        self.dry_run = BotConfig.DRY_RUN
    
    def place_market_order(self, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
        """
        Place a market order on Binance Futures
        
        Args:
            symbol: Trading pair (e.g., BTCUSDT)
            side: BUY or SELL
            quantity: Order quantity
        
        Returns:
            Order response dictionary
        """
        try:
            # Validate inputs
            validated = InputValidator.validate_market_order(symbol, side, quantity)
            symbol = validated["symbol"]
            side = validated["side"]
            quantity = validated["quantity"]
            
            # Check safety limits
            if quantity * 50000 > BotConfig.MAX_ORDER_VALUE:
                raise ValueError(f"❌ Order value exceeds limit of {BotConfig.MAX_ORDER_VALUE}")
            
            if self.dry_run:
                self.logger.log_order(
                    "MARKET", symbol, side, quantity, None, 
                    "DRY_RUN", order_id="SIM-001"
                )
                return {
                    "orderId": "SIM-001",
                    "symbol": symbol,
                    "side": side,
                    "quantity": quantity,
                    "status": "FILLED",
                    "executedQty": quantity,
                    "type": "MARKET",
                    "mode": "DRY_RUN"
                }
            
            # Prepare order parameters
            params = {
                "symbol": symbol,
                "side": side,
                "type": "MARKET",
                "quantity": quantity,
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
                "MARKET", symbol, side, quantity, None,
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
    """CLI interface for market orders"""
    if len(sys.argv) < 4:
        print("Usage: python market_orders.py <SYMBOL> <BUY|SELL> <QUANTITY>")
        print("Example: python market_orders.py BTCUSDT BUY 0.01")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = float(sys.argv[3])
    
    try:
        executor = MarketOrderExecutor()
        result = executor.place_market_order(symbol, side, quantity)
        print(f"\n✅ Order Executed Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()