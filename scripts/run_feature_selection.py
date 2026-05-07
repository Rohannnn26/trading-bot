#!/usr/bin/env python3
"""
Feature Selection Wrapper
Analyzes and selects best features using Mutual Information
Input: data/normalised_labels.csv
Output: data/final_data.csv

Usage:
    python scripts/run_feature_selection.py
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
    print("FEATURE SELECTION")
    print("=" * 70)

    # Create directories
    os.makedirs("data", exist_ok=True)

    input_file = "data/normalised_labels.csv"

    # Check if normalised_labels.csv exists
    if not os.path.exists(input_file):
        print(f"\nERROR: {input_file} not found!")
        print(f"Run first: python scripts/run_normalize.py")
        sys.exit(1)

    print("\n[1/2] Copying normalised_labels.csv to working directory...")
    shutil.copy(input_file, "normalised_labels.csv")
    print("[OK] Copied")

    print("[2/2] Running feature selection from src/analysis/feature_analysis.py...")
    try:
        # Execute the feature analysis script
        exec(open("src/analysis/feature_analysis.py").read())
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    # Move final_data.csv to data/
    if os.path.exists("final_data.csv"):
        shutil.move("final_data.csv", "data/final_data.csv")
        print("[OK] Saved to data/final_data.csv")

    # Move analysis_plots to data/
    if os.path.exists("analysis_plots"):
        shutil.move("analysis_plots", "data/analysis_plots")
        print("[OK] Moved to data/analysis_plots")

    print("\n" + "=" * 70)
    print("[SUCCESS] FEATURE SELECTION COMPLETE")
    print("=" * 70)
    print(f"\nNext step: python scripts/run_training.py")
    print("=" * 70)

    # Cleanup
    if os.path.exists("normalised_labels.csv"):
        os.remove("normalised_labels.csv")

if __name__ == "__main__":
    main()
