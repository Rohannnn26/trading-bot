import pandas as pd

# Load data
print("Loading data...")
df = pd.read_csv("raw_stock.csv")
df = df.iloc[::-1].reset_index(drop=True)
print("Data loaded successfully.")

price = df["close"]
volume = df["volume"]

# -------------------------
# Moving averages
# -------------------------
print("Calculating moving averages...")
sma20 = price.rolling(20).mean()
sma60 = price.rolling(60).mean()

df["p_sma20"] = price - sma20
df["p_sma60"] = price - sma60
df["p_div_sma60"] = price / sma60

# -------------------------
# Slopes
# -------------------------
# -------------------------
# Slopes
# -------------------------
print("Calculating slopes...")

# SMA20 slope using last 3 points
df["sma20_slope"] = sma20.rolling(3).apply(
    lambda x: (x.iloc[-1] - x.iloc[0]) / 2, raw=False
)

# SMA60 slope using last 6 points
df["sma60_slope"] = sma60.rolling(6).apply(
    lambda x: (x.iloc[-1] - x.iloc[0]) / 5, raw=False
)

# -------------------------
# Bollinger Bands
# -------------------------
print("Calculating Bollinger Bands...")
std20 = price.rolling(20).std()
ub = sma20 + 2 * std20
lb = sma20 - 2 * std20

df["bbp"] = (price - lb) / (ub - lb)
df["bbw"] = ub - lb

# -------------------------
# Volatility expansion
# -------------------------
print("Calculating volatility expansion...")
std5 = price.rolling(5).std()
df["vol_exp"] = std5 / std20

# -------------------------
# Volume features
# -------------------------
print("Calculating volume features...")
vol_mean20 = volume.rolling(20).mean()
df["vol_r20"] = volume / vol_mean20

# -------------------------
# VWAP (rolling 20)
# -------------------------
print("Calculating VWAP...")
vwap20 = (price * volume).rolling(20).sum() / volume.rolling(20).sum()

df["p_vwap20"] = price - vwap20
df["p_div_vwap20"] = price / vwap20

# -------------------------
# Return * volume
# -------------------------
print("Calculating return * volume...")
returns = price.pct_change()
df["ret_vol"] = returns * volume

# -------------------------
# Support / Resistance
# -------------------------
print("Calculating support / resistance...")
support100 = price.rolling(100).min()
res100 = price.rolling(100).max()

df["p_sup100"] = price - support100
df["p_res100"] = price - res100

# -------------------------
# Drop rows with NaN
# -------------------------
print("\nDropping rows with NaN...")
df = df.dropna()

# -------------------------
# Save file
# -------------------------
print("\nSaving features to CSV...\n")
df.to_csv("features_added.csv", index=False)

print("Features added and saved to features_added.csv")