import pandas as pd
import pickle
from sklearn.preprocessing import StandardScaler

print("Loading labeled data...")
df = pd.read_csv("labeled.csv")

# Preserve non-feature columns
meta_cols = ["date", "time", "label", "open", "high", "low", "close", "volume"]
features = df.drop(columns=meta_cols)

print("Normalizing features with StandardScaler...")
scaler = StandardScaler()
features_norm = pd.DataFrame(
    scaler.fit_transform(features),
    columns=features.columns,
    index=features.index
)

# Reconstruct dataframe
df_norm = pd.concat(
    [df[["date", "time", "high", "label"]].rename(columns={"high": "price"}), features_norm],
    axis=1
)

print("Saving normalized data...")
df_norm.to_csv("normalised_labels.csv", index=False)

print("Saving scaler...")
with open("scaler.pkl", "wb") as f:
    pickle.dump(scaler, f)
print("✓ Saved scaler.pkl")
