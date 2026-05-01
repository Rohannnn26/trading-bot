import logging
import requests
import os
from typing import Dict, Optional

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class FlatTradeClient:
    """FlatTrade API client for executing market orders."""

    BASE_URL = "https://piconnect.flattrade.in/PiConnectTP"

    def __init__(self, api_key: str):
        """
        Initialize FlatTrade client.

        Args:
            api_key (str): FlatTrade API key (uid and actid)
        """
        self.api_key = api_key
        self.base_url = self.BASE_URL
        logging.info("FlatTradeClient initialized")

        if not api_key or api_key.strip() == "":
            logging.warning("⚠️  FlatTrade API key is empty - orders will be simulated only")
            self.is_demo_mode = True
        else:
            self.is_demo_mode = False

    def _place_order(self, symbol: str, quantity: int, action: str) -> Dict:
        """
        Internal method to place orders on FlatTrade.

        Args:
            symbol (str): Trading symbol (e.g., 'RELIANCE', 'INFY')
            quantity (int): Number of shares
            action (str): 'B' for buy, 'S' for sell

        Returns:
            dict: API response with order details
        """
        # If in demo mode, return mock response
        if self.is_demo_mode:
            order_id = f"{action}_DEMO_{symbol}_{quantity}"
            logging.warning(f"DEMO MODE: {action} order would be placed (not actual)")
            return {
                "stat": "Ok",
                "oid": order_id,
                "status": "success",
                "message": "Order placed (DEMO MODE - API key not configured)"
            }

        try:
            payload = {
                "uid": self.api_key,           # User ID
                "actid": self.api_key,         # Account ID
                "exch": "NSE",                 # Exchange
                "tsym": f"{symbol}-EQ",        # Trading symbol
                "qty": str(quantity),          # Quantity as string
                "prc": "0",                    # Price (0 for market order)
                "prd": "I",                    # Product type (I = Intraday)
                "trantype": action,            # Transaction type (B or S)
                "prctyp": "MKT",              # Price type (MKT = market)
                "ret": "DAY",                  # Order retention
            }

            logging.info(f"Placing {action} order: {quantity} shares of {symbol}")
            logging.debug(f"Payload: {payload}")

            response = requests.post(
                f"{self.base_url}/PlaceOrder",
                json=payload,
                timeout=10
            )
            response.raise_for_status()

            result = response.json()
            logging.info(f"Order response: {result}")
            return result

        except requests.exceptions.Timeout:
            logging.error("FlatTrade API timeout - order not placed")
            return {"stat": "error", "message": "API timeout"}
        except requests.exceptions.ConnectionError:
            logging.error("FlatTrade API connection error")
            return {"stat": "error", "message": "Connection error"}
        except requests.exceptions.HTTPError as e:
            logging.error(f"FlatTrade API HTTP error: {e}")
            return {"stat": "error", "message": str(e)}
        except Exception as e:
            logging.error(f"Unexpected error placing order: {e}")
            return {"stat": "error", "message": str(e)}

    def execute_market_buy(self, symbol: str, quantity: int) -> Dict:
        """
        Execute a market buy order.

        Args:
            symbol (str): Trading symbol (e.g., 'RELIANCE', 'INFY')
            quantity (int): Number of shares to buy

        Returns:
            dict: Response with status and order_id

        Example:
            response = client.execute_market_buy('RELIANCE', 1)
            # Returns: {'stat': 'Ok', 'oid': 'order123', ...}
        """
        action_text = f"MARKET BUY: {quantity} shares of {symbol}"
        logging.info(f"EXECUTING {action_text}")

        result = self._place_order(symbol, quantity, "B")

        if result.get("stat") == "Ok":
            logging.info(f"✓ Buy order successful - Order ID: {result.get('oid')}")
        else:
            logging.error(f"✗ Buy order failed: {result.get('message', 'Unknown error')}")

        return result

    def execute_market_sell(self, symbol: str, quantity: int) -> Dict:
        """
        Execute a market sell order.

        Args:
            symbol (str): Trading symbol (e.g., 'RELIANCE', 'INFY')
            quantity (int): Number of shares to sell

        Returns:
            dict: Response with status and order_id

        Example:
            response = client.execute_market_sell('RELIANCE', 1)
            # Returns: {'stat': 'Ok', 'oid': 'order456', ...}
        """
        action_text = f"MARKET SELL: {quantity} shares of {symbol}"
        logging.info(f"EXECUTING {action_text}")

        result = self._place_order(symbol, quantity, "S")

        if result.get("stat") == "Ok":
            logging.info(f"✓ Sell order successful - Order ID: {result.get('oid')}")
        else:
            logging.error(f"✗ Sell order failed: {result.get('message', 'Unknown error')}")

        return result

    def is_order_successful(self, response: Dict) -> bool:
        """
        Check if an order was successfully placed.

        Args:
            response (dict): API response from order placement

        Returns:
            bool: True if order was successful
        """
        return response.get("stat") == "Ok"

    def get_order_id(self, response: Dict) -> Optional[str]:
        """
        Extract order ID from response.

        Args:
            response (dict): API response

        Returns:
            str: Order ID if successful, None otherwise
        """
        if self.is_order_successful(response):
            return response.get("oid")
        return None
