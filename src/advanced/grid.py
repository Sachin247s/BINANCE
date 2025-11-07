"""Grid Trading Strategy Implementation"""

import sys
import json
from typing import Dict, Any, List
import requests
from config import BotConfig
from utils import BotLogger, InputValidator, get_timestamp, create_signature

class GridTradingExecutor:
    """Execute grid trading strategy"""
    
    def __init__(self):
        BotConfig.validate_config()
        self.logger = BotLogger(BotConfig.LOG_FILE)
        self.api_key = BotConfig.BINANCE_API_KEY
        self.api_secret = BotConfig.BINANCE_API_SECRET
        self.base_url = BotConfig.get_base_url()
        self.dry_run = BotConfig.DRY_RUN
    
    def create_grid_orders(self, symbol: str, lower_price: float, upper_price: float,
                          num_grids: int, quantity_per_grid: float) -> Dict[str, Any]:
        """
        Create grid of buy and sell orders
        
        Args:
            symbol: Trading pair
            lower_price: Grid lower bound
            upper_price: Grid upper bound
            num_grids: Number of grid levels
            quantity_per_grid: Quantity per order
        
        Returns:
            Grid orders report
        """
        try:
            # Validate inputs
            if lower_price <= 0 or upper_price <= 0:
                raise ValueError("❌ Prices must be positive")
            if lower_price >= upper_price:
                raise ValueError("❌ Lower price must be < upper price")
            if num_grids < 3:
                raise ValueError("❌ Minimum 3 grid levels required")
            if quantity_per_grid <= 0:
                raise ValueError("❌ Quantity per grid must be positive")
            
            # Calculate grid levels
            price_step = (upper_price - lower_price) / (num_grids - 1)
            grid_levels = [lower_price + i * price_step for i in range(num_grids)]
            
            self.logger.log_info(
                f"Grid Trading: {symbol} | Levels: {num_grids} | "
                f"Price range: {lower_price} - {upper_price} | Qty/grid: {quantity_per_grid}"
            )
            
            buy_orders = []
            sell_orders = []
            
            # Create BUY orders for lower half of grid
            mid_point = num_grids // 2
            for i in range(mid_point):
                try:
                    price = grid_levels[i]
                    
                    if self.dry_run:
                        self.logger.log_order(
                            "GRID_BUY", symbol, "BUY", quantity_per_grid, price,
                            "DRY_RUN", order_id=f"SIM-GRID-BUY-{i+1}"
                        )
                        buy_orders.append({
                            "level": i + 1,
                            "price": price,
                            "quantity": quantity_per_grid,
                            "status": "DRY_RUN",
                            "orderId": f"SIM-GRID-BUY-{i+1}"
                        })
                    else:
                        params = {
                            "symbol": symbol,
                            "side": "BUY",
                            "type": "LIMIT",
                            "timeInForce": "GTC",
                            "quantity": quantity_per_grid,
                            "price": price,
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
                        buy_orders.append({
                            "level": i + 1,
                            "price": price,
                            "quantity": quantity_per_grid,
                            "orderId": order_data.get("orderId"),
                            "status": order_data.get("status")
                        })
                        
                        self.logger.log_order(
                            "GRID_BUY", symbol, "BUY", quantity_per_grid, price,
                            order_data.get("status", "UNKNOWN"),
                            order_id=str(order_data.get("orderId", ""))
                        )
                
                except Exception as e:
                    self.logger.log_error(symbol, f"Grid BUY level {i+1} failed: {str(e)}", e)
            
            # Create SELL orders for upper half
            for i in range(mid_point, num_grids):
                try:
                    price = grid_levels[i]
                    
                    if self.dry_run:
                        self.logger.log_order(
                            "GRID_SELL", symbol, "SELL", quantity_per_grid, price,
                            "DRY_RUN", order_id=f"SIM-GRID-SELL-{i+1}"
                        )
                        sell_orders.append({
                            "level": i + 1,
                            "price": price,
                            "quantity": quantity_per_grid,
                            "status": "DRY_RUN",
                            "orderId": f"SIM-GRID-SELL-{i+1}"
                        })
                    else:
                        params = {
                            "symbol": symbol,
                            "side": "SELL",
                            "type": "LIMIT",
                            "timeInForce": "GTC",
                            "quantity": quantity_per_grid,
                            "price": price,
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
                        sell_orders.append({
                            "level": i + 1,
                            "price": price,
                            "quantity": quantity_per_grid,
                            "orderId": order_data.get("orderId"),
                            "status": order_data.get("status")
                        })
                        
                        self.logger.log_order(
                            "GRID_SELL", symbol, "SELL", quantity_per_grid, price,
                            order_data.get("status", "UNKNOWN"),
                            order_id=str(order_data.get("orderId", ""))
                        )
                
                except Exception as e:
                    self.logger.log_error(symbol, f"Grid SELL level {i+1} failed: {str(e)}", e)
            
            return {
                "strategy": "GRID_TRADING",
                "symbol": symbol,
                "priceRange": {"lower": lower_price, "upper": upper_price},
                "gridLevels": num_grids,
                "gridPrices": [round(p, 2) for p in grid_levels],
                "buyOrders": buy_orders,
                "sellOrders": sell_orders,
                "status": "ACTIVE"
            }
        
        except Exception as e:
            self.logger.log_error(symbol, f"Grid trading error: {str(e)}", e)
            raise

def main():
    """CLI interface for grid trading"""
    if len(sys.argv) < 6:
        print("Usage: python grid.py <SYMBOL> <LOWER_PRICE> <UPPER_PRICE> <NUM_GRIDS> <QTY_PER_GRID>")
        print("Example: python grid.py BTCUSDT 40000 50000 10 0.01")
        print("         (Grid trade BTC between 40k-50k with 10 levels, 0.01 BTC per level)")
        sys.exit(1)
    
    symbol = sys.argv[1]
    lower = float(sys.argv[2])
    upper = float(sys.argv[3])
    grids = int(sys.argv[4])
    qty = float(sys.argv[5])
    
    try:
        executor = GridTradingExecutor()
        result = executor.create_grid_orders(symbol, lower, upper, grids, qty)
        print(f"\n✅ Grid Trading Strategy Created Successfully!")
        print(json.dumps(result, indent=2))
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    main()