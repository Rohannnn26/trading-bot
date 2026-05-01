import logging
import requests

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class FlatTradeClient:
    """FlatTrade API client for executing market orders."""

    def __init__(self, api_key, api_secret):
        self.api_key = api_key
        self.api_secret = api_secret
        logging.info("FlatTradeClient initialized")

    def execute_market_buy(self, symbol, quantity):
        """
        Execute a market buy order.

        Args:
            symbol (str): Trading symbol
            quantity (int): Number of shares to buy

        Returns:
            dict: Response with status and order_id
        """
        logging.info(f"EXECUTING MARKET BUY: {quantity} shares of {symbol}")

        # TODO: Replace with actual requests.post to FlatTrade API
        # Example implementation:
        # url = "https://api.flattrade.com/v1/orders"
        # headers = {
        #     "Authorization": f"Bearer {self.api_key}",
        #     "Content-Type": "application/json"
        # }
        # payload = {
        #     "symbol": symbol,
        #     "quantity": quantity,
        #     "order_type": "market",
        #     "transaction_type": "buy"
        # }
        # response = requests.post(url, json=payload, headers=headers)
        # return response.json()

        return {"status": "success", "order_id": "BUY123"}

    def execute_market_sell(self, symbol, quantity):
        """
        Execute a market sell order.

        Args:
            symbol (str): Trading symbol
            quantity (int): Number of shares to sell

        Returns:
            dict: Response with status and order_id
        """
        logging.info(f"EXECUTING MARKET SELL: {quantity} shares of {symbol}")

        # TODO: Replace with actual requests.post to FlatTrade API
        # Example implementation:
        # url = "https://api.flattrade.com/v1/orders"
        # headers = {
        #     "Authorization": f"Bearer {self.api_key}",
        #     "Content-Type": "application/json"
        # }
        # payload = {
        #     "symbol": symbol,
        #     "quantity": quantity,
        #     "order_type": "market",
        #     "transaction_type": "sell"
        # }
        # response = requests.post(url, json=payload, headers=headers)
        # return response.json()

        return {"status": "success", "order_id": "SELL123"}
