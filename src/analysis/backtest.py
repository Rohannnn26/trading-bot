import pandas as pd
import numpy as np
import pickle
import tensorflow as tf

def create_sequences(X, window_size):
    Xs = []
    for i in range(len(X) - window_size):
        Xs.append(X.iloc[i : i + window_size].values)
    return np.array(Xs)


print("Loading model...")
model = tf.keras.models.load_model("model_lstm.keras")

print("Loading encoder...")
with open("label_encoder.pkl","rb") as f:
    encoder = pickle.load(f)

print("Loading test dataset...")
df = pd.read_csv("test_data.csv")

df["date"] = pd.to_datetime(df["date"], format="%Y-%m-%d")

feature_cols = [c for c in df.columns if c not in ["date","time","price","label"]]

WINDOW_SIZE = 30

X_test_raw = df[feature_cols]

print("Creating test sequences...")
X_test_seq = create_sequences(X_test_raw, WINDOW_SIZE)

print(f"Test sequence shape: {X_test_seq.shape}")

print("Predicting...")
pred_probs = model.predict(X_test_seq, verbose=0)
pred_classes = np.argmax(pred_probs, axis=1)
pred_labels = encoder.inverse_transform(pred_classes)

# -----------------------------
# Trading Simulation
# -----------------------------
state = "NEUTRAL"
profit = 0.0

start_index = WINDOW_SIZE

for i in range(start_index, len(df)):

    price = df.iloc[i]["price"]
    date = df.iloc[i]["date"]
    action = pred_labels[i - WINDOW_SIZE]  # <-- KEY FIX
    # detect day change
    if i > 0:
        prev_date = df.iloc[i-1]["date"]
    else:
        prev_date = date

    if date != prev_date:

        if state == "LONG":
            profit += price
            profit -= price * 0.0002
            state = "NEUTRAL"

        elif state == "SHORT":
            profit -= price
            profit -= price * 0.0002
            state = "NEUTRAL"

    # -----------------------------
    # Trading rules
    # -----------------------------
    if state == "NEUTRAL":

        if action == "BUY":
            profit -= price
            profit -= price * 0.0002
            state = "LONG"

        elif action == "SELL":
            profit += price
            profit -= price * 0.0002
            state = "SHORT"

    elif state == "LONG":

        if action == "SELL":
            profit += price
            profit -= price * 0.0002
            state = "NEUTRAL"

    elif state == "SHORT":

        if action == "BUY":
            profit -= price
            profit -= price * 0.0002
            state = "NEUTRAL"

# -----------------------------
# Close position at last candle
# -----------------------------
last_price = df.iloc[-1]["price"]

if state == "LONG":
    profit += last_price
    profit -= last_price * 0.0002

elif state == "SHORT":
    profit -= last_price
    profit -= last_price * 0.0002

# -----------------------------
# Metrics
# -----------------------------
avg_price = df["price"].mean()

percent_profit = (profit / avg_price) * 100

print("\n===== Trading Results =====")
print(f"Profit: {profit:.2f}")
print(f"Average price: {avg_price:.2f}")
print(f"Profit %: {percent_profit:.2f}%")