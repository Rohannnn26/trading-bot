import pandas as pd
import matplotlib.pyplot as plt
import os

# Load dataset
df = pd.read_csv("features_added.csv")

# Remove non-numeric columns
df = df.drop(columns=["date", "time"])

# Create plots folder
os.makedirs("plots", exist_ok=True)

# Plot each column vs index
for col in df.columns:
    plt.figure(figsize=(10,4))
    plt.plot(df.index, df[col])
    plt.title(f"{col} vs index")
    plt.xlabel("index")
    plt.ylabel(col)
    plt.tight_layout()

    # Save plot
    plt.savefig(f"plots/{col}.png")
    # show also
    plt.show()
    plt.close()

print("All plots saved in ./plots/")