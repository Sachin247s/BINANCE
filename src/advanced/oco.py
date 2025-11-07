"""One-Cancels-Other (OCO) Order Implementation"""

import sys
import json
from typing import Dict, Any
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class OCOOrderExecutor:
    """Execute One-Cancels-Other orders on Binance Futures"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.dry_run = BotConfig.DRY_RUN
    
    def place_oco_order(self, symbol: str, side: str, quantity: float,
                       take_profit_price: float, stop_loss_price: float) -> Dict[str, Any]:
        """
        Place OCO (One-Cancels-Other) order
        Entry with simultaneous TP and SL orders
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            quantity: Order quantity
            take_profit_price: Take profit exit price
            stop_loss_price: Stop loss exit price
        
        Returns:
            Combined order response
        """
        try:
            validated = InputValidator.validate_market_order(symbol, side, quantity)
            symbol = validated["symbol"]
            side = validated["side"]
            
            # Validate prices
            if take_profit_price <= 0 or stop_loss_price <= 0:
                raise ValueError("❌ TP and SL prices must be positive")
            
            if side == "BUY" and take_profit_price <= stop_loss_price:
                raise ValueError("❌ For BUY: TP price must be > SL price")
            
            if side == "SELL" and take_profit_price >= stop_loss_price:
                raise ValueError("❌ For SELL: TP price must be < SL price")
            
            if self.dry_run:
                self.logger.log_order(
                    "OCO", symbol, side, quantity, take_profit_price,
                    "DRY_RUN", order_id="SIM-004",
                    tp=take_profit_price, sl=stop_loss_price
                )
                return {
                    "orderId": "SIM-004",
                    "symbol": symbol,
                    "side": side,
                    "quantity": quantity,
                    "takeProfitPrice": take_profit_price,
                    "stopLossPrice": stop_loss_price,
                    "status": "NEW",
                    "type": "OCO"
                }
            
            # Place entry order first
            entry_params = {
                "symbol": symbol,
                "side": side,
                "type": "MARKET",
                "quantity": quantity,
                "timestamp": get_timestamp()
            }
            
            query_string = "&".join([f"{k}={v}" for k, v in entry_params.items()])
            signature = create_signature(query_string, self.api_secret)
            entry_params["signature"] = signature
            
            headers = {"X-MBX-APIKEY": self.api_key}
            url = f"{self.base_url}/fapi/v1/order"
            
            response = requests.post(url, headers=headers, params=entry_params, timeout=10)
            response.raise_for_status()
            entry_data = response.json()
            
            # Now place exit orders (TP and SL)
            exit_side = "SELL" if side == "BUY" else "BUY"
            
            tp_params = {
                "symbol": symbol,
                "side": exit_side,
                "type": "LIMIT",
                "timeInForce": "GTC",
                "quantity": quantity,
                "price": take_profit_price,
                "timestamp": get_timestamp()
            }
            
            query_string = "&".join([f"{k}={v}" for k, v in tp_params.items()])
            signature = create_signature(query_string, self.api_secret)
            tp_params["signature"] = signature
            
            tp_response = requests.post(url, headers=headers, params=tp_params, timeout=10)
            tp_response.raise_for_status()
            tp_data = tp_response.json()
            
            # Place SL order
            sl_params = {
                "symbol": symbol,
                "side": exit_side,
                "type": "STOP_MARKET",
                "timeInForce": "GTC",
                "quantity": quantity,
                "stopPrice": stop_loss_price,
                "timestamp": get_timestamp()
            }
            
            query_string = "&".join([f"{k}={v}" for k, v in sl_params.items()])
            signature = create_signature(query_string, self.api_secret)
            sl_params["signature"] = signature
            
            sl_response = requests.post(url, headers=headers, params=sl_params, timeout=10)
            sl_response.raise_for_status()
            sl_data = sl_response.json()
            
            combined_response = {
                "entryOrder": entry_data,
                "takeProfitOrder": tp_data,
                "stopLossOrder": sl_data,
                "type": "OCO"
            }
            
            self.logger.log_order(
                "OCO", symbol, side, quantity, take_profit_price,
                "SUBMITTED", order_id=str(entry_data.get("orderId", "")),
                tp_order_id=str(tp_data.get("orderId", "")),
                sl_order_id=str(sl_data.get("orderId", ""))
            )
            
            return combined_response
        
        except Exception as e:
            self.logger.log_error(symbol, f"OCO error: {str(e)}", e)
            raise

def main():
    """CLI interface for OCO orders"""
    if len(sys.argv) < 6:
        print("Usage: python oco.py <SYMBOL> <BUY|SELL> <QUANTITY> <TP_PRICE> <SL_PRICE>")
        print("Example: python oco.py BTCUSDT BUY 0.01 45000 35000")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    quantity = float(sys.argv[3])
    tp_price = float(sys.argv[4])
    sl_price = float(sys.argv[5])
    
    try:
        executor = OCOOrderExecutor()
        result = executor.place_oco_order(symbol, side, quantity, tp_price, sl_price)
        print(f"\n✅ OCO Order Placed Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()