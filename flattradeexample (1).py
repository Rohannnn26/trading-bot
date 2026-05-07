import requests

API_KEY = "XXX"
BASE_URL = "https://piconnect.flattrade.in/PiConnectTP"

def _place_order(symbol: str, qty: int, action: str) -> dict:
    payload = {
        "uid": API_KEY,
        "actid": API_KEY,
        "exch": "NSE",
        "tsym": f"{symbol}-EQ",
        "qty": str(qty),
        "prc": "0",
        "prd": "I",          # Intraday
        "trantype": action,  # "B" or "S"
        "prctyp": "MKT",
        "ret": "DAY",
    }
    r = requests.post(f"{BASE_URL}/PlaceOrder", json=payload)
    r.raise_for_status()
    return r.json()

def buy(symbol: str, qty: int) -> dict:
    """Buy `qty` shares of `symbol` (e.g. 'INFY', 'RELIANCE')."""
    return _place_order(symbol, qty, "B")

def sell(symbol: str, qty: int) -> dict:
    """Sell `qty` shares of `symbol` (e.g. 'INFY', 'RELIANCE')."""
    return _place_order(symbol, qty, "S")
