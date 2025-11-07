"""Time-Weighted Average Price (TWAP) Strategy Implementation"""

import sys
import json
import time
from typing import Dict, Any, List
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class TWAPExecutor:
    """Execute TWAP (Time-Weighted Average Price) strategy"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.dry_run = BotConfig.DRY_RUN
    
    def execute_twap(self, symbol: str, side: str, total_quantity: float,
                    duration_seconds: int, num_intervals: int) -> Dict[str, Any]:
        """
        Execute TWAP strategy - split large order into smaller chunks
        
        Args:
            symbol: Trading pair
            side: BUY or SELL
            total_quantity: Total quantity to trade
            duration_seconds: Total execution time
            num_intervals: Number of slices
        
        Returns:
            Combined execution report
        """
        try:
            validated = InputValidator.validate_market_order(symbol, side, total_quantity)
            symbol = validated["symbol"]
            side = validated["side"]
            
            if num_intervals <= 0 or duration_seconds <= 0:
                raise ValueError("❌ Intervals and duration must be positive")
            
            qty_per_slice = total_quantity / num_intervals
            time_interval = duration_seconds / num_intervals
            
            self.logger.log_info(
                f"TWAP Strategy: {symbol} {side} | "
                f"Total: {total_quantity} | Slices: {num_intervals} | "
                f"Per slice: {qty_per_slice} | Interval: {time_interval}s"
            )
            
            executed_orders = []
            
            for i in range(num_intervals):
                try:
                    if self.dry_run:
                        self.logger.log_order(
                            "TWAP", symbol, side, qty_per_slice, None,
                            "DRY_RUN", order_id=f"SIM-TWAP-{i+1}"
                        )
                        executed_orders.append({
                            "slice": i + 1,
                            "quantity": qty_per_slice,
                            "status": "DRY_RUN",
                            "orderId": f"SIM-TWAP-{i+1}"
                        })
                    else:
                        # Place market order for this slice
                        params = {
                            "symbol": symbol,
                            "side": side,
                            "type": "MARKET",
                            "quantity": qty_per_slice,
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
                        executed_orders.append({
                            "slice": i + 1,
                            "orderId": order_data.get("orderId"),
                            "quantity": qty_per_slice,
                            "status": order_data.get("status")
                        })
                        
                        self.logger.log_order(
                            "TWAP", symbol, side, qty_per_slice, None,
                            order_data.get("status", "UNKNOWN"),
                            order_id=str(order_data.get("orderId", "")),
                            slice=f"{i+1}/{num_intervals}"
                        )
                    
                    # Wait before next slice (except after last one)
                    if i < num_intervals - 1:
                        time.sleep(time_interval)
                
                except Exception as e:
                    self.logger.log_error(symbol, f"TWAP slice {i+1} failed: {str(e)}", e)
                    raise
            
            return {
                "strategy": "TWAP",
                "symbol": symbol,
                "side": side,
                "totalQuantity": total_quantity,
                "numSlices": num_intervals,
                "executedOrders": executed_orders,
                "status": "COMPLETED"
            }
        
        except Exception as e:
            self.logger.log_error(symbol, f"TWAP error: {str(e)}", e)
            raise

def main():
    """CLI interface for TWAP strategy"""
    if len(sys.argv) < 6:
        print("Usage: python twap.py <SYMBOL> <BUY|SELL> <TOTAL_QTY> <DURATION_SECS> <NUM_INTERVALS>")
        print("Example: python twap.py BTCUSDT BUY 1.0 3600 12")
        print("         (Buy 1 BTC over 1 hour in 12 slices)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    side = sys.argv[2]
    total_qty = float(sys.argv[3])
    duration = int(sys.argv[4])
    intervals = int(sys.argv[5])
    
    try:
        executor = TWAPExecutor()
        result = executor.execute_twap(symbol, side, total_qty, duration, intervals)
        print(f"\n✅ TWAP Strategy Executed Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()