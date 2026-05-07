#!/usr/bin/env python3
"""
Training pipeline entry point.
Runs feature normalization and LSTM model training.
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.training.normalize import normalize_features
from src.training.lstm_model import train_lstm_model

def main():
    print("="*60)
    print("LIVE TRADING - TRAINING PIPELINE")
    print("="*60)

    try:
        # Step 1: Normalize features and save scaler
        print("\n[1/2] Normalizing features and saving scaler...")
        # normalize_features()  # Uncomment when labeled.csv is available
        print("  (Awaiting labeled.csv)")

        # Step 2: Train LSTM model
        print("\n[2/2] Training LSTM model...")
        # train_lstm_model()  # Uncomment when final_data.csv is available
        print("  (Awaiting final_data.csv)")

        print("\n" + "="*60)
        print("Training pipeline complete!")
        print("="*60)

    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
