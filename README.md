// ...existing code...
# Minute-level Trading Pipeline — End-to-end README

This repository contains an end-to-end pipeline to fetch minute-level OHLCV data, engineer features, create labels, normalize and analyze features, select the final feature set, train a neural network classifier and simulate a trading strategy from model predictions.

Quick run order (recommended)
1. Fetch raw data:
   - python3 get_raw_data.py
   - [get_raw_data.py](get_raw_data.py)
2. Add features:
   - python3 add_features.py
   - [add_features.py](add_features.py)
3. Generate labels:
   - python3 add_labels.py
   - [add_labels.py](add_labels.py)
4. Normalize features:
   - python3 normalize_features.py
   - [normalize_features.py](normalize_features.py)
5. (Optional) Inspect feature distributions:
   - python3 feature_distribution_by_label.py
   - [feature_distribution_by_label.py](feature_distribution_by_label.py)
6. Feature selection pipeline:
   - python3 feature_selection_pipeline.py
   - [feature_selection_pipeline.py](feature_selection_pipeline.py)
7. Train model:
   - python3 training.py
   - [training.py](training.py)
8. Test / backtest:
   - python3 testing.py
   - [testing.py](testing.py)

All produced artifacts are saved to the repo (examples: `raw_stock.csv`, `labeled.csv`, `normalised_labels.csv`, `final_data.csv`, `model.h5`, `label_encoder.pkl`, `test_data.csv`).

Files in this repo (quick links)
- [get_raw_data.py](get_raw_data.py)
- [add_features.py](add_features.py)
- [add_labels.py](add_labels.py)
- [normalize_features.py](normalize_features.py)
- [feature_distribution_by_label.py](feature_distribution_by_label.py)
- [feature_selection_pipeline.py](feature_selection_pipeline.py)
- [training.py](training.py)
- [testing.py](testing.py)
- [plot_features.py](plot_features.py)
- [features_added.csv](features_added.csv)
- [final_data.csv](final_data.csv)
- [labeled.csv](labeled.csv)
- [normalised_labels.csv](normalised_labels.csv)
- [raw_stock.csv](raw_stock.csv)
- [test_data.csv](test_data.csv)
- [model.h5](model.h5)
- [label_encoder.pkl](label_encoder.pkl)
- [training.png](training.png)
- [output.png](output.png)
- analysis_plots:
  - [analysis_plots/feature_MI_ranking.png](analysis_plots/feature_MI_ranking.png)
  - [analysis_plots/correlation_heatmap.png](analysis_plots/correlation_heatmap.png)
- feature_distributions (examples):
  - [feature_distributions/bbp.png](feature_distributions/bbp.png)
  - [feature_distributions/p_sma20.png](feature_distributions/p_sma20.png)
  - [feature_distributions/bbw.png](feature_distributions/bbw.png)
  - [feature_distributions/p_div_sma60.png](feature_distributions/p_div_sma60.png)
- [README.md](README.md)

# Detailed file-by-file explanation

## get_raw_data.py — fetch minute-level OHLCV
- What it does:
  - Repeatedly requests a market candles endpoint, following pagination using a `prevTimestamp` returned by the API.
  - Has retry logic on network errors and small delays to avoid rate limits.
  - Converts timestamps to IST, writes rows as: date, time, open, high, low, close, volume into `raw_stock.csv`.
- Why it matters:
  - Provides the raw minute granularity data needed to compute intraday technical features and labels.
- See: [get_raw_data.py](get_raw_data.py)

## add_features.py — reverse order & compute features
- High level:
  - Loads `raw_stock.csv`, reverses order to linear time (oldest -> newest) using:
    - df = df.iloc[::-1].reset_index(drop=True)
  - Computes moving averages, slopes, Bollinger Bands, volatility, volume features, VWAP and related derivatives, and stores results to `features_added.csv`.
- Key features and one-line intuition:
  - p_sma20 = price - sma20
    - Measures short-term momentum relative to the 20-period moving average.
  - p_sma60 = price - sma60
    - Measures longer-term momentum relative to the 60-period moving average.
  - p_div_sma60 = price / sma60
    - Ratio indicating relative price strength vs longer-term trend.
  - sma20_slope
    - Short-term trend slope (how quickly 20MA is changing).
  - sma60_slope
    - Longer-term trend slope, useful for trend-filtering.
  - sma60_slope (rolling using more points)
    - Smooths slope estimate for robustness.
  - bbp (Bollinger Band Position)
    - Normalized position of price within Bollinger Bands; indicates whether price is near upper/lower band (overbought/oversold).
  - bbw (Bollinger Band Width)
    - Band width = volatility estimate; larger = higher volatility.
  - vol_exp = std5 / std20
    - Volatility expansion ratio; highlights recent spikes vs background volatility.
  - vol_r20 = volume / vol_mean20
    - Volume relative to 20-period average; highlights unusual volume.
  - VWAP (rolling 20)
    - Price-volume weighted trend; indicates where the “center” of traded volume lies.
- Why reverse step matters:
  - Raw data may be returned newest-first; reversing ensures all rolling windows compute forward in time properly.
- See: [add_features.py](add_features.py) and output CSV: [features_added.csv](features_added.csv)

## add_labels.py — sliding-window labeling
- Logic:
  - WINDOW = 70 (i.e., 70 minutes on each side)
  - For each index i (skip edges where insufficient window), take window = close[i-WINDOW : i+WINDOW+1]
  - If current equals window.max() => label "SELL"
  - If current equals window.min() => label "BUY"
  - Else => "HOLD"
  - Drop rows without labels and save to `labeled.csv`.
- Why:
  - This is a simple peak/trough-based labeling: local maxima become SELL signals, local minima become BUY signals; HOLD otherwise.
- See: [add_labels.py](add_labels.py) and [labeled.csv](labeled.csv)

## normalize_features.py — z-score normalization
- What:
  - Loads `labeled.csv`, constructs `price` column from `high` (project-specific choice), removes raw OHLCV columns, z-score normalizes feature columns:
    - features_norm = (features - features.mean()) / features.std()
  - Reconstructs dataframe and saves `normalised_labels.csv`.
- Why:
  - Normalized features are essential for mutual information/statistical comparisons and for neural network training stability.
- See: [normalize_features.py](normalize_features.py) and [normalised_labels.csv](normalised_labels.csv)

## feature_distribution_by_label.py — visualize per-label KDEs
- What:
  - Loads `normalised_labels.csv`, removes extreme tails (keep 2.5–97.5 percentile), plots KDE per label (BUY/SELL/HOLD) for each feature and saves images to `feature_distributions/{feature}.png`.
- Purpose:
  - Quick visual check for features that separate the classes (BUY vs SELL vs HOLD).
- Example images:
  - ![p_sma20](feature_distributions/p_sma20.png) — how price offset from SMA20 distributes by label.
  - ![bbp](feature_distributions/bbp.png) — Bollinger Band Position.
- Observations:
  - The `bbp.png` plot shows a clear separation pattern (peaks/shape differences) between labels, indicating `bbp` is a discriminative feature.
  - When a feature shows distinct class-wise KDE shapes, it often has high mutual information and is useful to the model.
- See: [feature_distribution_by_label.py](feature_distribution_by_label.py) and folder: [feature_distributions/](feature_distributions)

## feature_selection_pipeline.py — MI ranking + correlation pruning
- What it does:
  - Loads `normalised_labels.csv`.
  - Encodes labels to numeric map: {"BUY":1,"SELL":-1,"HOLD":0}.
  - Computes mutual information between features and labels with `mutual_info_classif`.
  - Saves a MI ranking plot: [analysis_plots/feature_MI_ranking.png](analysis_plots/feature_MI_ranking.png)
  - Computes the correlation matrix and saves `analysis_plots/correlation_heatmap.png`.
  - Removes highly correlated features (threshold = 0.8) using a greedy selection over MI-ranked features to avoid redundancy.
  - Saves final dataset `final_data.csv` containing: date, time, price, selected features, label.
- Why:
  - MI finds relevant features; correlation pruning avoids multicollinearity and reduces feature set size for simpler models.
- See: [feature_selection_pipeline.py](feature_selection_pipeline.py) and analysis plots:
  - [analysis_plots/feature_MI_ranking.png](analysis_plots/feature_MI_ranking.png)
  - [analysis_plots/correlation_heatmap.png](analysis_plots/correlation_heatmap.png)
  - [final_data.csv](final_data.csv)

## training.py — model training
- What:
  - Loads final dataset (selected features) and splits into train/test periods (counts training and testing days).
  - Feature / target split, label encoding via sklearn `LabelEncoder`.
  - Balances training set with SMOTE (Synthetic Minority Oversampling) to reduce class imbalance.
  - Builds a simple feed-forward neural network (example architecture: Dense(64) -> Dense(32) -> Dense(3, softmax)).
  - Compiles with `adam` and `sparse_categorical_crossentropy`, trains for 15 epochs with batch_size 256.
  - Saves `model.h5`, `label_encoder.pkl`, and `test_data.csv` (held-out test dataset).
- Important outputs:
  - `model.h5` (trained model)
  - `label_encoder.pkl` (encoder)
  - `test_data.csv` (used by testing/backtest)
- See: [training.py](training.py) and output image: [training.png](training.png)

## testing.py — predict & trading simulation
- What:
  - Loads `model.h5` and `label_encoder.pkl`.
  - Reads `test_data.csv` and predicts class probabilities for each sample.
  - Decodes predicted classes to labels (BUY/SELL/HOLD).
  - Runs a trading simulation with a simple state machine:
    - state ∈ {NEUTRAL, LONG, SHORT}
    - When a new day is detected, any open position is closed at that day's price (with small trading fee).
    - Execution rules:
      - NEUTRAL + BUY => open LONG (buy at price)
      - NEUTRAL + SELL => open SHORT (sell at price)
      - LONG + SELL => close LONG to NEUTRAL
      - SHORT + BUY => close SHORT to NEUTRAL
    - Commission: each trade subtracts price * 0.0002 as fee.
  - Prints final trading results (profit, average price, profit%).
- Example trading results saved/displayed:
  - ===== Trading Results =====
  - Profit: 113.13
  - Average price: 1149.81
  - Profit %: 9.84%
- See: [testing.py](testing.py) and final plot images: [output.png](output.png)

## Example run snippet (bash)
- Fetch and build dataset:
  - python3 get_raw_data.py
  - python3 add_features.py
  - python3 add_labels.py
  - python3 normalize_features.py
- Analyze & select features:
  - python3 feature_distribution_by_label.py
  - python3 feature_selection_pipeline.py
- Train & test:
  - python3 training.py
  - python3 testing.py

# Saved example visuals
- Feature distributions (examples):
  - ![bbp](feature_distributions/bbp.png)
  - ![p_sma20](feature_distributions/p_sma20.png)
- Analysis plots:
  - ![MI ranking](analysis_plots/feature_MI_ranking.png)
  - ![Correlation heatmap](analysis_plots/correlation_heatmap.png)
- Training / Output:
  - ![training](training.png)
  - ![output](output.png)

# Pipeline summary & final artifacts
- Training days: 58
- Testing days: 15

- Final trading output (example):
  - ===== Trading Results =====
  - Profit: 113.13
  - Average price: 1149.81
  - Profit %: 9.84%

- we made around 10% profits in three weeks of trading with 3 months of training