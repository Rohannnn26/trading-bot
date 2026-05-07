#!/usr/bin/env python3
"""
Feature Engineering Wrapper
Adds 14 technical indicators to data/raw_stock.csv
Outputs: data/features_added.csv

Usage:
    python scripts/run_feature_engineering.py
"""

import sys
import os
import shutil
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

def main():
    print("=" * 70)
    print("FEATURE ENGINEERING PIPELINE")
    print("=" * 70)

    # Create data directory
    os.makedirs("data", exist_ok=True)

    input_file = "data/raw_stock.csv"

    # Check if raw_stock.csv exists
    if not os.path.exists(input_file):
        print(f"\nERROR: {input_file} not found!")
        print(f"Run first: python scripts/run_fetch_data.py")
        sys.exit(1)

    # Copy to root for processing
    print("\n[1/3] Copying raw_stock.csv to working directory...")
    shutil.copy(input_file, "raw_stock.csv")
    print("[OK] Copied")

    print("[2/3] Running feature engineering from src/data_pipeline/feature_engineering.py...")
    try:
        # Execute the feature engineering script
        exec(open("src/data_pipeline/feature_engineering.py").read())
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("[3/3] Moving features_added.csv to data/...")
    if os.path.exists("features_added.csv"):
        shutil.move("features_added.csv", "data/features_added.csv")
        print("[OK] Saved to data/features_added.csv")

        print("\n" + "=" * 70)
        print("[SUCCESS] FEATURE ENGINEERING COMPLETE")
        print("=" * 70)
        print(f"\nNext step: python scripts/run_label_generator.py")
        print("=" * 70)
    else:
        print("ERROR: features_added.csv not created!")
        sys.exit(1)

    # Cleanup
    if os.path.exists("raw_stock.csv"):
        os.remove("raw_stock.csv")

if __name__ == "__main__":
    main()
