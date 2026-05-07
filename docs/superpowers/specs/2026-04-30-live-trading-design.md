# Minute-Level Live Trading Pipeline & Model Upgrade Design

## Overview
This document specifies the design for a real-time, end-to-end trading pipeline using minute-level Upstox data for feature generation, and FlatTrade APIs for execution. It also outlines an upgrade from a feed-forward Dense Neural Network (DNN) to a Long Short-Term Memory (LSTM) network to better capture sequential, time-series relationships in minute-by-minute market data.

## 1. Upgraded Model Architecture (LSTM)
The current model evaluates single minutes in isolation. The new model will look at a rolling window of recent minutes to predict the next action.

### Data Preparation
*   **Windowing:** Transform the tabular dataset into overlapping sequences. For a given time `t`, the input feature vector will be `X[t - window_size + 1 : t]`. A window size of `15` to `30` minutes is recommended.
*   **Target:** `y[t]` remains the label (`BUY`, `SELL`, `HOLD`) for the current minute `t`.
*   **Balancing:** Replace SMOTE (which breaks temporal sequences) with `class_weights` during model training to handle the imbalance between `HOLD` (majority) and `BUY`/`SELL` (minority) classes.
*   **Normalization:** Save the StandardScaler/MinMaxScaler fitted on the training data to a file (e.g., `scaler.pkl`) so it can be applied to real-time data identically.

### Neural Network Architecture
1.  **Input Layer:** `Shape (window_size, num_features)`
2.  **LSTM Layer:** 64 units, `return_sequences=False`
3.  **Dropout:** 0.3 (to reduce overfitting)
4.  **Dense Layer:** 32 units, ReLU activation
5.  **Output Layer:** 3 units, Softmax activation (Probabilities for BUY, SELL, HOLD)

### Output Artifacts
*   `model_lstm.h5`
*   `label_encoder.pkl`
*   `scaler.pkl` (NEW)

---

## 2. Live Execution Pipeline (`live_trader.py`)
A single, long-running Python script that wakes up every minute to fetch data, compute features, predict, and execute trades via the FlatTrade API.

### State Management
*   A local file `trade_state.json` tracks the current position.
*   Schema: `{"state": "NEUTRAL" | "LONG" | "SHORT", "entry_price": 1000, "last_action_time": "2026-04-30 10:15:00"}`
*   On startup, `live_trader.py` loads this file to resume operation without losing track of open positions if the script crashes.

### Initialization (Startup)
1.  Load `model_lstm.h5`, `label_encoder.pkl`, and `scaler.pkl`.
2.  Load `trade_state.json`.
3.  Fetch the last `MAX(window_size, 100)` minutes of 1-minute candle data from Upstox to pre-fill rolling indicators (like `sma60`) and the LSTM sequence window.
4.  Initialize FlatTrade API client.

### Execution Loop (Runs every 1 minute)
1.  **Sleep & Wake:** Calculate seconds until the start of the next minute (e.g., `10:16:00`). `time.sleep()` until that exact second + a small buffer (e.g., 2 seconds) to ensure the candle is closed.
2.  **Fetch Data:** Query Upstox for the latest 1-min candle.
3.  **Update Memory:** Append the new candle to an in-memory `pandas.DataFrame`. Keep the DataFrame size bounded (e.g., last 200 rows) by dropping old rows.
4.  **Compute Features:** Call `add_features` logic on the DataFrame to calculate the latest rolling metrics (`sma20`, `sma60`, `bbp`, etc.).
5.  **Normalize & Window:** Select the current row's raw features. Apply `scaler.transform()`. Extract the last `window_size` normalized rows and reshape to `(1, window_size, num_features)`.
6.  **Predict:** Run `model.predict(X_live)`. Decode the output probabilities to the highest confidence label (`BUY`, `SELL`, `HOLD`).
7.  **Trading Logic & Execution (FlatTrade API):**
    *   **If State == NEUTRAL:**
        *   Predict `BUY` ➔ Execute Market BUY order. Update state to `LONG`. Save to disk.
        *   Predict `SELL` ➔ Execute Market SELL (Short) order. Update state to `SHORT`. Save to disk.
    *   **If State == LONG:**
        *   Predict `SELL` ➔ Execute Market SELL order to close position. Update state to `NEUTRAL`. Save to disk.
        *   Predict `BUY` ➔ Ignore (already LONG).
    *   **If State == SHORT:**
        *   Predict `BUY` ➔ Execute Market BUY order to cover position. Update state to `NEUTRAL`. Save to disk.
        *   Predict `SELL` ➔ Ignore (already SHORT).
    *   **If Predict `HOLD`:** Do nothing.

### Error Handling
*   **Data Fetching Errors:** If Upstox times out, log the error and skip the current minute's prediction. The loop continues on the next minute.
*   **Execution Errors:** If the FlatTrade API returns an error or times out during order placement, **do not** update `trade_state.json`. This ensures the script re-evaluates the position state on the next minute. Add retry logic for timeouts.
