import pandas as pd
import numpy as np
import pickle
from datetime import datetime

from sklearn.preprocessing import LabelEncoder
from imblearn.over_sampling import SMOTE

import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense

print("Loading dataset...")
df = pd.read_csv("final_data.csv")

df["date"] = pd.to_datetime(df["date"], format="%d-%m-%Y")

# -----------------------------
# Split train / test by date
# -----------------------------
train_start = pd.to_datetime("01-12-2025", format="%d-%m-%Y")
train_end = pd.to_datetime("21-02-2026", format="%d-%m-%Y")

test_start = pd.to_datetime("22-02-2026", format="%d-%m-%Y")
test_end = pd.to_datetime("16-03-2026", format="%d-%m-%Y")

train_df = df[(df["date"] >= train_start) & (df["date"] <= train_end)]
test_df = df[(df["date"] >= test_start) & (df["date"] <= test_end)]

# -----------------------------
# Count trading days
# -----------------------------
train_days = train_df["date"].nunique()
test_days = test_df["date"].nunique()

print(f"Training days: {train_days}")
print(f"Testing days: {test_days}")

# -----------------------------
# Feature / target split
# -----------------------------
feature_cols = [c for c in df.columns if c not in ["date","time","price","label"]]

X_train = train_df[feature_cols]
y_train = train_df["label"]

# encode labels
encoder = LabelEncoder()
y_train_enc = encoder.fit_transform(y_train)

# -----------------------------
# Balance classes with SMOTE
# -----------------------------
print("Applying SMOTE balancing...")
smote = SMOTE(random_state=42)

X_train_bal, y_train_bal = smote.fit_resample(X_train, y_train_enc)

print("Balanced class distribution:")
print(pd.Series(y_train_bal).value_counts())

# -----------------------------
# Neural Network
# -----------------------------
model = Sequential([
    Dense(64, activation="relu", input_shape=(X_train_bal.shape[1],)),
    Dense(32, activation="relu"),
    Dense(3, activation="softmax")
])

model.compile(
    optimizer="adam",
    loss="sparse_categorical_crossentropy",
    metrics=["accuracy"]
)

print("Training model...")

model.fit(
    X_train_bal,
    y_train_bal,
    epochs=15,
    batch_size=256,
    verbose=1
)

# -----------------------------
# Save model + encoder
# -----------------------------
print("Saving model...")

model.save("model.h5")

with open("label_encoder.pkl","wb") as f:
    pickle.dump(encoder,f)

# save test dataset for testing.py
test_df.to_csv("test_data.csv", index=False)

print("Training complete.")
print("Saved:")
print(" - model.h5")
print(" - label_encoder.pkl")
print(" - test_data.csv")