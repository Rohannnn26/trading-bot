# Project Structure

This document describes the organized folder structure for the Live Trading Pipeline with LSTM Model.

## Directory Layout

```
live-trading-lstm/
│
├── src/                          # Source code
│   ├── __init__.py
│   │
│   ├── data_pipeline/            # Data fetching and preprocessing
│   │   ├── __init__.py
│   │   ├── upstox_fetcher.py    # Fetch raw market data from Upstox
│   │   ├── label_processor.py   # Add trading labels to data
│   │   └── feature_engineering.py # Compute technical indicators
│   │
│   ├── training/                 # Model training and normalization
│   │   ├── __init__.py
│   │   ├── normalize.py         # StandardScaler normalization & persistence
│   │   └── lstm_model.py        # LSTM model training with sliding windows
│   │
│   ├── live_trading/             # Live trading execution
│   │   ├── __init__.py
│   │   ├── engine.py            # Main trading loop
│   │   ├── features.py          # Live feature computation
│   │   ├── api_client.py        # FlatTrade API integration
│   │   └── state_manager.py     # Trade state persistence
│   │
│   └── analysis/                 # Analysis and backtesting
│       ├── __init__.py
│       ├── backtest.py          # Strategy backtesting simulation
│       ├── feature_analysis.py  # Feature importance and selection
│       ├── plot_utils.py        # Visualization utilities
│       └── distribution_analysis.py # Feature distribution analysis
│
├── data/                         # Data storage
│   ├── raw/                     # Raw unprocessed data
│   │   └── stock_data.csv       # 1-minute OHLCV candles
│   └── processed/               # Processed datasets
│       ├── labeled.csv          # Data with trading labels
│       ├── final_data.csv       # Features + labels (training data)
│       └── normalised_labels.csv # Normalized features with labels
│
├── models/                       # Model artifacts storage
│   ├── lstm/                    # LSTM model directory
│   │   ├── model_lstm.h5        # Trained LSTM model
│   │   ├── config.yaml          # Model configuration
│   │   └── metadata.json        # Training metadata
│   └── legacy/                  # Previous model versions (archived)
│       └── model.h5             # Old DNN model (deprecated)
│
├── artifacts/                    # Training and trading artifacts
│   ├── models/                  # Model checkpoints
│   ├── scalers/                 # Fitted scalers for feature normalization
│   │   └── scaler.pkl           # StandardScaler fitted on training data
│   ├── logs/                    # Trading execution logs
│   │   └── live_trader.log      # Real-time trading log
│   └── state/                   # Trading state persistence
│       └── trade_state.json     # Current position & entry price
│
├── scripts/                      # Entry point scripts
│   ├── run_training.py          # Execute training pipeline
│   ├── run_live_trading.py      # Start live trading engine
│   └── run_backtest.py          # Run strategy backtest
│
├── tests/                        # Unit and integration tests
│   ├── __init__.py
│   └── test_live_trader.py      # Live trader tests
│
├── notebooks/                    # Jupyter notebooks (analysis & exploration)
│   └── (exploratory notebooks)
│
├── docs/                         # Documentation
│   ├── analysis/                # Analysis outputs and visualizations
│   │   ├── how_we_got_api.png   # API discovery documentation
│   │   ├── output.png           # Training results visualization
│   │   ├── training.png         # Training curves
│   │   ├── feature_distributions/  # Feature distribution plots
│   │   └── ...
│   ├── reports/                 # Final reports
│   │   └── report.tex           # LaTeX report
│   ├── notes.md                 # Project notes
│   └── (other documentation)
│
├── .git/                         # Git repository
├── .gitignore                    # Git ignore rules
├── README.md                     # Original project README
├── PROJECT_STRUCTURE.md          # This file
└── run_pipeline.sh               # Pipeline execution script
```

## File Organization Rationale

### `/src` - Source Code
Organized by **functional domains** rather than file types:

- **data_pipeline/**: Everything related to data ingestion and preprocessing
- **training/**: Feature scaling, model training, and model persistence
- **live_trading/**: Real-time trading execution (engine, features, API client)
- **analysis/**: Backtesting, analysis, and visualization

### `/data` - Data Files
Clear separation between raw and processed data:

- **raw/**: Original data from external sources (Upstox API)
- **processed/**: Intermediate and final processed datasets

### `/models` - Trained Models
- **lstm/**: Current LSTM model directory with all related artifacts
- **legacy/**: Archive for previous model versions

### `/artifacts` - Runtime Artifacts
Stores outputs from training and live trading:

- **models/**: Model checkpoints and versions
- **scalers/**: Fitted StandardScaler for feature normalization
- **logs/**: Trading execution logs
- **state/**: Persistent trading state (for crash recovery)

### `/scripts` - Entry Points
Simple, clean entry points for all major operations:

- `run_training.py`: Train the model
- `run_live_trading.py`: Start live trading
- `run_backtest.py`: Evaluate strategy on historical data

### `/tests` - Test Suite
Unit and integration tests for all modules.

### `/docs` - Documentation
Analysis results, reports, and project documentation.

## Usage

### Training
```bash
python scripts/run_training.py
```
Outputs: `artifacts/scalers/scaler.pkl`, `models/lstm/model_lstm.h5`, `artifacts/models/label_encoder.pkl`

### Live Trading
```bash
python scripts/run_live_trading.py
```
Requires: Model artifacts + API credentials
Outputs: `artifacts/logs/live_trader.log`, `artifacts/state/trade_state.json`

### Backtesting
```bash
python scripts/run_backtest.py
```
Evaluates strategy on historical test data.

## Key Features of This Structure

✅ **Separation of Concerns**: Each module has a clear responsibility
✅ **Scalability**: Easy to add new modules or features
✅ **Testability**: Organized structure supports unit testing
✅ **Discoverability**: Clear naming makes it easy to find code
✅ **Maintainability**: Related files are grouped logically
✅ **Production-Ready**: Follows Python project best practices

## Adding New Code

- New data processing logic → `src/data_pipeline/`
- New model implementations → `src/training/` (new file)
- New trading strategies → `src/live_trading/`
- New analyses → `src/analysis/`
- New entry points → `scripts/`
- New tests → `tests/`

## Configuration

Configuration files (if needed):
- Model config: `models/lstm/config.yaml`
- Training config: (add to `src/training/`)
- API credentials: (add to `.env` or secrets management)

---

Last Updated: 2026-05-01
