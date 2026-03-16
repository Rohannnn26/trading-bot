import pandas as pd
import numpy as np

WINDOW = 70

print("Loading features file...")
df = pd.read_csv("features_added.csv")
print("Loaded.")

close = df["close"].values

labels = []

print("Generating labels...")

for i in range(len(df)):

    # skip edges
    if i < WINDOW or i >= len(df) - WINDOW:
        labels.append(None)
        continue

    window = close[i-WINDOW : i+WINDOW+1]
    current = close[i]

    if current == window.max():
        labels.append("SELL")

    elif current == window.min():
        labels.append("BUY")

    else:
        labels.append("HOLD")

df["label"] = labels

print("Dropping rows without labels...")
df = df.dropna(subset=["label"])

print("Saving labeled dataset...")
df.to_csv("labeled.csv", index=False)

print("Done. Saved to labeled.csv")