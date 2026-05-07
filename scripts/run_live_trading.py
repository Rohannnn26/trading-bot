#!/usr/bin/env python3
"""
Live trading execution entry point.
Continuously fetches market data, makes predictions, and executes trades.
"""

import sys
from pathlib import Path

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.live_trading.engine import main as start_live_trading

def main():
    print("="*60)
    print("LIVE TRADING ENGINE - START")
    print("="*60)
    print("\nRequirements:")
    print("  ✓ artifacts/models/lstm/model_lstm.h5")
    print("  ✓ artifacts/scalers/scaler.pkl")
    print("  ✓ artifacts/models/lstm/label_encoder.pkl")
    print("  ✓ FlatTrade API credentials configured")
    print("  ✓ Upstox API access enabled")
    print("\n" + "-"*60)

    try:
        start_live_trading()
    except KeyboardInterrupt:
        print("\n\nLive trading stopped by user.")
    except Exception as e:
        print(f"\n✗ Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
