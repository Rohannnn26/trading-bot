import pandas as pd
import numpy as np
import os
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.feature_selection import mutual_info_classif

# Handle both direct execution and wrapper script execution
if os.path.exists("data/normalised_labels.csv"):
    filepath = "data/normalised_labels.csv"
elif os.path.exists("normalised_labels.csv"):
    filepath = "normalised_labels.csv"
else:
    raise FileNotFoundError("normalised_labels.csv not found in data/ or current directory")

print("Loading dataset...")
df = pd.read_csv(filepath)

# -----------------------------
# Encode labels
# -----------------------------
label_map = {"BUY":1,"SELL":-1,"HOLD":0}
y = df["label"].map(label_map)

# -----------------------------
# Define feature columns
# -----------------------------
ignore_cols = ["date","time","price","label"]
features = [c for c in df.columns if c not in ignore_cols]

X = df[features]

# -----------------------------
# Mutual Information
# -----------------------------
print("Computing Mutual Information...")

mi = mutual_info_classif(X, y)

mi_df = pd.DataFrame({
    "feature":features,
    "MI":mi
})

mi_df = mi_df.sort_values("MI",ascending=False)

print("\nFeature ranking:")
print(mi_df)

# -----------------------------
# Save MI bar plot
# -----------------------------
os.makedirs("data/analysis_plots",exist_ok=True)

plt.figure(figsize=(10,6))
sns.barplot(
    x="MI",
    y="feature",
    data=mi_df,
    order=mi_df["feature"]
)

plt.title("Feature Importance (Mutual Information)")
plt.tight_layout()
plt.savefig("data/analysis_plots/feature_MI_ranking.png")
plt.close()

# -----------------------------
# Correlation Matrix
# -----------------------------
print("Computing correlation matrix...")

corr = X.corr()

plt.figure(figsize=(12,10))
sns.heatmap(
    corr,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0
)

plt.title("Feature Correlation Matrix")
plt.tight_layout()
plt.savefig("data/analysis_plots/correlation_heatmap.png")
plt.close()

# -----------------------------
# Remove correlated features
# -----------------------------
print("Removing highly correlated features...")

threshold = 0.8
selected = []

for feature in mi_df["feature"]:

    keep = True

    for sel in selected:
        if abs(corr.loc[feature, sel]) > threshold:
            keep = False
            break

    if keep:
        selected.append(feature)

# keep only top 5
# selected = selected[:5]

# print total number of features selected
print(f"\nTotal features selected: {len(selected)}")
print("\nFinal selected features:")
print(selected)

# -----------------------------
# Final dataset
# -----------------------------
final_cols = ["date","time","price"] + selected + ["label"]

final_df = df[final_cols]

print("Saving final_data.csv...")
final_df.to_csv("data/final_data.csv",index=False)

print("\nPipeline complete.")
print("Saved:")
print(" - data/analysis_plots/feature_MI_ranking.png")
print(" - data/analysis_plots/correlation_heatmap.png")
print(" - data/final_data.csv")