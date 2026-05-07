import pandas as pd
import numpy as np
import pickle
from datetime import datetime

from sklearn.preprocessing import LabelEncoder
from sklearn.utils.class_weight import compute_class_weight

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, LSTM, Dropout

WINDOW_SIZE = 15

def create_sequences(X, y, window_size):
    """Create overlapping sequences for LSTM training."""
    Xs, ys = [], []
    for i in range(len(X) - window_size):
        Xs.append(X.iloc[i : i + window_size].values)
        ys.append(y.iloc[i + window_size])
    return np.array(Xs), np.array(ys)

print("Loading dataset...")
df = pd.read_csv("final_data.csv")
df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

# Split train / test by date
train_start = pd.to_datetime("01-12-2025", format="%d-%m-%Y")
train_end = pd.to_datetime("21-02-2026", format="%d-%m-%Y")
test_start = pd.to_datetime("22-02-2026", format="%d-%m-%Y")
test_end = pd.to_datetime("16-03-2026", format="%d-%m-%Y")

train_df = df[(df["date"] >= train_start) & (df["date"] <= train_end)].reset_index(drop=True)
test_df = df[(df["date"] >= test_start) & (df["date"] <= test_end)].reset_index(drop=True)

print(f"Training days: {train_df['date'].nunique()}")
print(f"Testing days: {test_df['date'].nunique()}")

# Feature / target split
feature_cols = [c for c in df.columns if c not in ["date", "time", "price", "label"]]

X_train_raw = train_df[feature_cols]
y_train_raw = train_df["label"]

# Encode labels
encoder = LabelEncoder()
y_train_enc = pd.Series(encoder.fit_transform(y_train_raw))

print(f"Creating sequences of window size {WINDOW_SIZE}...")
X_train_seq, y_train_seq = create_sequences(X_train_raw, y_train_enc, WINDOW_SIZE)

print(f"Sequence shape: {X_train_seq.shape}")
print(f"Label shape: {y_train_seq.shape}")

# Compute class weights to handle imbalance
print("Computing class weights...")
classes = np.unique(y_train_seq)
weights = compute_class_weight(class_weight='balanced', classes=classes, y=y_train_seq)
class_weights = dict(zip(classes, weights))
print(f"Class weights: {class_weights}")

# LSTM Neural Network
print("\nBuilding LSTM model...")
model = Sequential([
    LSTM(64, input_shape=(WINDOW_SIZE, len(feature_cols))),
    Dropout(0.3),
    Dense(32, activation="relu"),
    Dense(3, activation="softmax")
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

print("Training LSTM model...")
model.fit(
    X_train_seq,
    y_train_seq,
    epochs=15,
    batch_size=256,
    class_weight=class_weights,
    verbose=1
)

# Save model + encoder
print("\nSaving artifacts...")
model.save("model_lstm.h5")
print("✓ Saved model_lstm.h5")

with open("label_encoder.pkl", "wb") as f:
    pickle.dump(encoder, f)
print("✓ Saved label_encoder.pkl")

test_df.to_csv("test_data.csv", index=False)
print("✓ Saved test_data.csv")

print("\nTraining complete.")
