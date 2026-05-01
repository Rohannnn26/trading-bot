#!/usr/bin/env python3
"""
Backtest entry point.
Simulates trading strategies on historical data.
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.analysis.backtest import main as run_backtest

def main():
    print("="*60)
    print("BACKTESTING - STRATEGY EVALUATION")
    print("="*60)
    print("\nRequirements:")
    print("  ✓ model.h5 (trained model)")
    print("  ✓ label_encoder.pkl")
    print("  ✓ test_data.csv")
    print("\n" + "-"*60)

    try:
        run_backtest()
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
