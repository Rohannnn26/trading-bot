"""
Feature computation for both batch and live trading.
Computes all rolling technical indicators from OHLCV data.
"""

import pandas as pd
import numpy as np


def compute_features(df):
    """
    Compute technical features for trading signals.

    Args:
        df (pd.DataFrame): DataFrame with columns [date, time, open, high, low, close, volume]

    Returns:
        pd.DataFrame: Original DataFrame with feature columns added
    """
    df = df.copy()
    price = df["close"]
    volume = df["volume"]

    # Moving averages
    sma20 = price.rolling(20).mean()
    sma60 = price.rolling(60).mean()

    df["p_sma20"] = price - sma20
    df["p_sma60"] = price - sma60
    df["p_div_sma60"] = price / sma60

    # SMA Slopes
    df["sma20_slope"] = sma20.rolling(3).apply(
        lambda x: (x.iloc[-1] - x.iloc[0]) / 2 if len(x) == 3 else np.nan, raw=False
    )
    df["sma60_slope"] = sma60.rolling(6).apply(
        lambda x: (x.iloc[-1] - x.iloc[0]) / 5 if len(x) == 6 else np.nan, raw=False
    )

    # Bollinger Bands
    std20 = price.rolling(20).std()
    ub = sma20 + 2 * std20
    lb = sma20 - 2 * std20

    df["bbp"] = (price - lb) / (ub - lb)
    df["bbw"] = ub - lb

    # Volatility expansion
    std5 = price.rolling(5).std()
    df["vol_exp"] = std5 / std20

    # Volume features
    vol_mean20 = volume.rolling(20).mean()
    df["vol_r20"] = volume / vol_mean20

    # VWAP (rolling 20)
    vwap20 = (price * volume).rolling(20).sum() / volume.rolling(20).sum()
    df["p_vwap20"] = price - vwap20
    df["p_div_vwap20"] = price / vwap20

    # Return * volume
    returns = price.pct_change()
    df["ret_vol"] = returns * volume

    # Support / Resistance (100-period)
    support100 = price.rolling(100).min()
    res100 = price.rolling(100).max()

    df["p_sup100"] = price - support100
    df["p_res100"] = price - res100

    return df


def get_feature_columns():
    """Return list of feature column names (excludes date, time, OHLCV, label)."""
    return [
        "p_sma20", "p_sma60", "p_div_sma60",
        "sma20_slope", "sma60_slope",
        "bbp", "bbw",
        "vol_exp",
        "vol_r20",
        "p_vwap20", "p_div_vwap20",
        "ret_vol",
        "p_sup100", "p_res100"
    ]
