import pandas as pd

print("Loading labeled data...")
df = pd.read_csv("labeled.csv")

print("Creating price column from high...")
df["price"] = df["high"]

print("Dropping unwanted columns...")
df = df.drop(columns=["open", "high", "low", "close", "volume"])

print("Separating metadata and labels...")
date_time = df[["date", "time"]]
price = df["price"]
labels = df["label"]

features = df.drop(columns=["date", "time", "price", "label"])

print("Normalizing feature columns (z-score)...")
features_norm = (features - features.mean()) / features.std()

print("Reconstructing final dataset...")
df_norm = pd.concat(
    [date_time, price, features_norm, labels],
    axis=1
)

print("Saving normalized dataset...")
df_norm.to_csv("normalised_labels.csv", index=False)

print("Done. Saved to normalised_labels.csv")