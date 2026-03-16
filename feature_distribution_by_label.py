import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import os

print("Loading dataset...")
df = pd.read_csv("normalised_labels.csv")

print("Creating output folder...")
os.makedirs("feature_distributions", exist_ok=True)

labels = ["BUY", "SELL", "HOLD"]

colors = {
    "BUY": "blue",
    "SELL": "orange",
    "HOLD": "green"
}

# Ignore non-feature columns
ignore_cols = ["date","time","price","label"]

features = [c for c in df.columns if c not in ignore_cols]

print("Generating distribution plots...")

for feature in features:

    plt.figure(figsize=(10,5))

    low = df[feature].quantile(0.025)
    high = df[feature].quantile(0.975)

    for label in labels:

        subset = df[df["label"] == label][feature]
        subset = subset[(subset >= low) & (subset <= high)]

        kde = subset.plot(
            kind="kde",
            linewidth=2,
            color=colors[label],
            label=label
        )

        x, y = kde.lines[-1].get_data()
        plt.fill_between(x, y, alpha=0.5, color=colors[label])

    plt.title(f"{feature} distribution by label (95%)")
    plt.xlabel(feature)
    plt.ylabel("Density")
    plt.legend()

    plt.tight_layout()

    plt.savefig(f"feature_distributions/{feature}.png")
    print(f"Saved plot for {feature}")
    plt.close()

print("All plots saved to feature_distributions/")