"""
Live Trading Pipeline with FlatTrade Integration
Continuously fetches 1-minute candles, computes features, predicts actions, and executes trades.
"""

import time
import json
import os
import pickle
import logging
import pandas as pd
import numpy as np
from datetime import datetime
import requests
from dotenv import load_dotenv

from tensorflow.keras.models import load_model
from src.live_trading.api_client import FlatTradeClient
from src.live_trading.features import compute_features, get_feature_columns

# Load environment variables from .env file
load_dotenv()

# ========================
# Configuration & Logging
# ========================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("artifacts/logs/live_trader.log"),
        logging.StreamHandler()
    ]
)

# Configuration from environment or defaults
WINDOW_SIZE = 15
SYMBOL = os.getenv("TRADING_SYMBOL", "RELIANCE")  # Trading symbol without exchange prefix
QUANTITY = int(os.getenv("TRADING_QUANTITY", "1"))
STATE_FILE = "artifacts/state/trade_state.json"
MAX_ROLLING_SIZE = 200  # Keep last 200 candles in memory

# FlatTrade API credentials from .env
FLATTRADE_API_KEY = os.getenv("FLATTRADE_API_KEY", "").strip()

# Paths to model artifacts
MODEL_PATH = "models/lstm/model_lstm.h5"
SCALER_PATH = "artifacts/scalers/scaler.pkl"
ENCODER_PATH = "artifacts/models/label_encoder.pkl"

# ========================
# State Management
# ========================
def load_state():
    """Load trading state from disk."""
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    if os.path.exists(STATE_FILE):
        try:
            with open(STATE_FILE, "r") as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Error loading state file: {e}")
            return get_initial_state()
    return get_initial_state()


def get_initial_state():
    """Return initial state dictionary."""
    return {
        "state": "NEUTRAL",
        "entry_price": 0.0,
        "last_action_time": None,
        "total_trades": 0,
        "session_start": datetime.now().isoformat()
    }


def save_state(state):
    """Save trading state to disk."""
    try:
        os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
        with open(STATE_FILE, "w") as f:
            json.dump(state, f, indent=2)
        logging.debug(f"State saved: {state['state']}")
    except Exception as e:
        logging.error(f"Error saving state: {e}")


# ========================
# Data Fetching
# ========================
def get_latest_candle():
    """
    Fetch the latest 1-minute candle from Upstox.

    Returns:
        list: Candle data [timestamp, open, high, low, close, volume]
    """
    try:
        # Map symbol to Upstox instrument key
        symbol_map = {
            "RELIANCE": "NSE_EQ|INE062A01020",
            "TCS": "NSE_EQ|INE002A01015",
            "INFY": "NSE_EQ|INE040A01013",
            "HDFC": "NSE_EQ|INE001A01015",
        }

        instrument_key = symbol_map.get(SYMBOL, f"NSE_EQ|{SYMBOL}")

        url = "https://service.upstox.com/chart/open/v3/candles"
        params = {
            "instrumentKey": instrument_key,
            "interval": "I1",  # 1-minute interval
            "limit": 2  # Get last 2 candles
        }

        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()

        data = r.json()
        candles = data.get("data", {}).get("candles", [])

        if not candles or len(candles) < 1:
            logging.warning("No candles returned from Upstox")
            return None

        # Return the most recent candle
        candle = candles[0]
        logging.debug(f"Fetched candle: {candle}")
        return candle

    except requests.exceptions.Timeout:
        logging.error("Upstox API timeout")
        return None
    except requests.exceptions.RequestException as e:
        logging.error(f"Upstox API error: {e}")
        return None
    except Exception as e:
        logging.error(f"Error fetching candle: {e}")
        return None


def prefetch_historical_candles(num_candles=100):
    """
    Prefetch historical candles to initialize rolling indicators.

    Args:
        num_candles (int): Number of historical candles to fetch

    Returns:
        pd.DataFrame: DataFrame with OHLCV data and computed features
    """
    try:
        symbol_map = {
            "RELIANCE": "NSE_EQ|INE062A01020",
            "TCS": "NSE_EQ|INE002A01015",
            "INFY": "NSE_EQ|INE040A01013",
            "HDFC": "NSE_EQ|INE001A01015",
        }

        instrument_key = symbol_map.get(SYMBOL, f"NSE_EQ|{SYMBOL}")

        logging.info(f"Prefetching {num_candles} historical candles for {SYMBOL}...")
        url = "https://service.upstox.com/chart/open/v3/candles"
        params = {
            "instrumentKey": instrument_key,
            "interval": "I1",
            "limit": num_candles
        }

        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()

        data = r.json()
        candles = data.get("data", {}).get("candles", [])

        if not candles:
            logging.warning("No historical candles returned")
            return pd.DataFrame()

        # Build DataFrame from candles
        records = []
        for candle in reversed(candles):  # Reverse to chronological order
            candle_time = datetime.fromisoformat(candle[0])
            records.append({
                "date": candle_time.date(),
                "time": candle_time.time(),
                "open": float(candle[1]),
                "high": float(candle[2]),
                "low": float(candle[3]),
                "close": float(candle[4]),
                "volume": int(candle[5])
            })

        df = pd.DataFrame(records)
        logging.info(f"✓ Prefetched {len(df)} candles")
        return df

    except Exception as e:
        logging.error(f"Error prefetching historical candles: {e}")
        return pd.DataFrame()


# ========================
# Feature Processing
# ========================
def normalize_features(df_raw, scaler):
    """
    Normalize features using the fitted scaler.

    Args:
        df_raw (pd.DataFrame): Raw data with features
        scaler: Fitted StandardScaler

    Returns:
        np.ndarray: Normalized features
    """
    feature_cols = get_feature_columns()
    X_raw = df_raw[feature_cols].values
    X_norm = scaler.transform(X_raw)
    return X_norm


# ========================
# Trading Logic
# ========================
def predict_action(model, X_live, encoder):
    """
    Predict trading action from LSTM model.

    Args:
        model: Loaded LSTM model
        X_live (np.ndarray): Shaped (1, window_size, num_features)
        encoder: Label encoder

    Returns:
        str: Predicted action (BUY, SELL, HOLD)
    """
    try:
        pred_probs = model.predict(X_live, verbose=0)[0]
        pred_class = np.argmax(pred_probs)
        action = encoder.inverse_transform([pred_class])[0]
        confidence = pred_probs[pred_class]
        logging.info(f"Prediction: {action} (confidence: {confidence:.2%})")
        return action
    except Exception as e:
        logging.error(f"Error in prediction: {e}")
        return "HOLD"


def execute_action(action, state, client):
    """
    Execute trading action based on prediction and current state.

    Args:
        action (str): Predicted action
        state (dict): Current trading state
        client: FlatTrade API client

    Returns:
        dict: Updated state
    """
    if action == "HOLD":
        logging.info("No action (HOLD predicted)")
        return state

    current_state = state["state"]

    # State machine logic
    if current_state == "NEUTRAL":
        if action == "BUY":
            logging.info(f"Sending BUY order for {QUANTITY} shares of {SYMBOL}...")
            res = client.execute_market_buy(SYMBOL, QUANTITY)
            if client.is_order_successful(res):
                state["state"] = "LONG"
                state["entry_price"] = 0.0
                state["last_action_time"] = datetime.now().isoformat()
                state["total_trades"] = state.get("total_trades", 0) + 1
                save_state(state)
                logging.info(f"✓ Position: LONG (Order ID: {client.get_order_id(res)})")
            else:
                logging.error(f"Buy order failed: {res}")

        elif action == "SELL":
            logging.info(f"Sending SHORT order for {QUANTITY} shares of {SYMBOL}...")
            res = client.execute_market_sell(SYMBOL, QUANTITY)
            if client.is_order_successful(res):
                state["state"] = "SHORT"
                state["entry_price"] = 0.0
                state["last_action_time"] = datetime.now().isoformat()
                state["total_trades"] = state.get("total_trades", 0) + 1
                save_state(state)
                logging.info(f"✓ Position: SHORT (Order ID: {client.get_order_id(res)})")
            else:
                logging.error(f"Sell order failed: {res}")

    elif current_state == "LONG":
        if action == "SELL":
            logging.info(f"Sending SELL (close) order for {QUANTITY} shares of {SYMBOL}...")
            res = client.execute_market_sell(SYMBOL, QUANTITY)
            if client.is_order_successful(res):
                state["state"] = "NEUTRAL"
                state["entry_price"] = 0.0
                state["last_action_time"] = datetime.now().isoformat()
                state["total_trades"] = state.get("total_trades", 0) + 1
                save_state(state)
                logging.info(f"✓ Position closed: NEUTRAL (Order ID: {client.get_order_id(res)})")
            else:
                logging.error(f"Close order failed: {res}")
        else:
            logging.debug("Already LONG, ignoring non-SELL action")

    elif current_state == "SHORT":
        if action == "BUY":
            logging.info(f"Sending BUY (cover) order for {QUANTITY} shares of {SYMBOL}...")
            res = client.execute_market_buy(SYMBOL, QUANTITY)
            if client.is_order_successful(res):
                state["state"] = "NEUTRAL"
                state["entry_price"] = 0.0
                state["last_action_time"] = datetime.now().isoformat()
                state["total_trades"] = state.get("total_trades", 0) + 1
                save_state(state)
                logging.info(f"✓ Position covered: NEUTRAL (Order ID: {client.get_order_id(res)})")
            else:
                logging.error(f"Cover order failed: {res}")
        else:
            logging.debug("Already SHORT, ignoring non-BUY action")

    return state


# ========================
# Main Loop
# ========================
def main():
    """
    Main live trading loop.
    Runs continuously, waking up at the start of each minute.
    """
    logging.info("="*70)
    logging.info("LIVE TRADING SYSTEM - STARTING")
    logging.info("="*70)

    # Check configuration
    logging.info(f"Configuration:")
    logging.info(f"  Symbol: {SYMBOL}")
    logging.info(f"  Quantity: {QUANTITY}")
    logging.info(f"  API Key: {'Configured' if FLATTRADE_API_KEY else 'NOT SET (Demo mode)'}")
    logging.info(f"  Model: {MODEL_PATH}")
    logging.info(f"  Scaler: {SCALER_PATH}")

    # Load models and artifacts
    try:
        logging.info("\nLoading models and artifacts...")
        if not os.path.exists(MODEL_PATH):
            logging.error(f"Model file not found: {MODEL_PATH}")
            logging.error("Run 'python scripts/run_training.py' to train the model")
            return

        model = load_model(MODEL_PATH)
        with open(SCALER_PATH, "rb") as f:
            scaler = pickle.load(f)
        with open(ENCODER_PATH, "rb") as f:
            encoder = pickle.load(f)
        logging.info("✓ Models and artifacts loaded successfully")
    except FileNotFoundError as e:
        logging.error(f"Missing required file: {e}")
        return
    except Exception as e:
        logging.error(f"Error loading models: {e}")
        return

    # Initialize FlatTrade client
    try:
        client = FlatTradeClient(api_key=FLATTRADE_API_KEY)
        logging.info("✓ FlatTrade client initialized")
    except Exception as e:
        logging.error(f"Error initializing FlatTrade client: {e}")
        return

    # Load initial state
    state = load_state()
    logging.info(f"Initial State: {state['state']}")

    # Prefetch historical data for rolling indicators
    logging.info(f"\nInitializing trading window...")
    df_rolling = prefetch_historical_candles(num_candles=100)
    if df_rolling.empty:
        logging.warning("Could not prefetch historical data, starting with empty rolling window")
        df_rolling = pd.DataFrame(columns=["date", "time", "open", "high", "low", "close", "volume"])

    feature_cols = get_feature_columns()

    logging.info("="*70)
    logging.info("LIVE TRADING STARTED - Waiting for market data...")
    logging.info("="*70)

    # Main execution loop
    iteration = 0
    try:
        while True:
            iteration += 1

            # 1. Sleep until next minute
            now = datetime.now()
            seconds_to_next_minute = 60 - now.second
            logging.debug(f"[Iteration {iteration}] Sleeping {seconds_to_next_minute}s until next minute...")
            time.sleep(seconds_to_next_minute + 1)  # +1s buffer for candle to close

            try:
                # 2. Fetch latest candle
                raw_candle = get_latest_candle()
                if raw_candle is None:
                    logging.warning("[Iteration {iteration}] Failed to fetch candle, skipping...")
                    continue

                # Convert candle to DataFrame row
                candle_time = datetime.fromisoformat(raw_candle[0])
                candle_price = float(raw_candle[4])  # Close price

                logging.info(f"[{candle_time.strftime('%H:%M:%S')}] Candle: O={raw_candle[1]} H={raw_candle[2]} L={raw_candle[3]} C={candle_price}")

                new_row = pd.DataFrame([{
                    "date": candle_time.date(),
                    "time": candle_time.time(),
                    "open": float(raw_candle[1]),
                    "high": float(raw_candle[2]),
                    "low": float(raw_candle[3]),
                    "close": float(raw_candle[4]),
                    "volume": int(raw_candle[5])
                }])

                # 3. Update rolling DataFrame
                df_rolling = pd.concat([df_rolling, new_row], ignore_index=True)

                # Keep only recent data
                if len(df_rolling) > MAX_ROLLING_SIZE:
                    df_rolling = df_rolling.tail(MAX_ROLLING_SIZE).reset_index(drop=True)

                # 4. Compute features
                df_with_features = compute_features(df_rolling)

                # 5. Prepare input for LSTM
                if len(df_with_features) < WINDOW_SIZE:
                    logging.debug(
                        f"Not enough data yet ({len(df_with_features)} < {WINDOW_SIZE}), "
                        "skipping prediction"
                    )
                    continue

                # Get last window_size rows with features
                df_window = df_with_features[feature_cols].tail(WINDOW_SIZE)

                # Normalize
                X_norm = normalize_features(df_window, scaler)

                # Reshape for LSTM (1, window_size, num_features)
                X_live = np.expand_dims(X_norm, axis=0)

                logging.debug(f"Input shape: {X_live.shape}")

                # 6. Predict
                action = predict_action(model, X_live, encoder)

                # 7. Execute
                state = execute_action(action, state, client)

            except Exception as e:
                logging.error(f"Error in execution loop: {e}", exc_info=True)
                continue

    except KeyboardInterrupt:
        logging.info("\n" + "="*70)
        logging.info("LIVE TRADING STOPPED BY USER")
        logging.info("="*70)
    except Exception as e:
        logging.error(f"Unexpected error: {e}", exc_info=True)
    finally:
        logging.info("="*70)
        logging.info("LIVE TRADER SHUTDOWN")
        logging.info(f"Final State: {state['state']}")
        logging.info(f"Total Trades: {state.get('total_trades', 0)}")
        logging.info("="*70)


if __name__ == "__main__":
    main()
