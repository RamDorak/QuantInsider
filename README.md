# Quant Trading Analytics Application

A comprehensive real-time quantitative trading analytics application that ingests live Binance market data, performs advanced analytics, and provides interactive visualizations through a Streamlit dashboard.

## Features

**Note**: All timestamps displayed in the application are shown in IST (Indian Standard Time, UTC+5:30).

### Data Ingestion
- Real-time WebSocket connection to Binance ticker streams
- Automatic reconnection and error handling
- Batched database writes for performance
- Support for multiple trading pairs simultaneously

### Analytics
- **Price Statistics**: Mean, std, min, max, percentiles, VWAP
- **Spread Analysis**: Price spread between pairs with normalization
- **Z-Score**: Mean-reversion analysis with configurable lookback
- **Regression**: OLS, Huber, and Theil-Sen regression for hedge ratio estimation
- **Correlation**: Rolling correlation matrices and pair-wise analysis
- **ADF Test**: Augmented Dickey-Fuller test for stationarity
- **Kalman Filter**: Dynamic hedge ratio estimation
- **Backtest**: Simple mean-reversion strategy backtesting

### Visualization
- Interactive Plotly charts with zoom, pan, and hover
- Real-time price charts (line and candlestick)
- Spread and z-score dual-axis charts
- Correlation heatmaps
- Regression scatter plots
- Volume charts

### Alerts
- Custom alert rules (z-score, spread, correlation thresholds)
- Real-time alert evaluation
- Alert history and trigger tracking

### AI Chatbot Assistant
- Gemini-powered trading recommendations
- Context-aware analysis of current market data
- Strategy suggestions based on quantitative metrics
- Educational explanations of trading concepts
- Parameter optimization recommendations

### Data Export
- CSV export for statistics tables
- Historical data download

## Architecture

The application follows a modular, extensible architecture:

```
┌─────────────────┐
│  Binance WS     │
│  (Data Source)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  WebSocket      │
│  Client         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐      ┌──────────────┐
│  Data Ingestion │─────▶│   SQLite     │
│  Service        │      │   Storage    │
└────────┬────────┘      └──────────────┘
         │
         ▼
┌─────────────────┐
│  Analytics      │
│  Engine         │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│  Streamlit      │
│  Dashboard      │
└─────────────────┘
```

### Components

1. **Data Layer** (`backend/data/`)
   - `websocket_client.py`: Binance WebSocket client
   - `storage.py`: SQLite database operations
   - `ingestion.py`: Data ingestion service with batching

2. **Analytics Engine** (`backend/analytics/`)
   - Modular analytics modules inheriting from `AnalyticsBase`
   - Each module is independent and extensible

3. **Frontend** (`frontend/`)
   - Streamlit-based dashboard
   - Reusable chart and control components
   - Multi-page navigation

4. **Alert System** (`backend/alerts/`)
   - Rule-based alert evaluation
   - Persistent storage

## Installation

### Prerequisites
- Python 3.10 or higher
- pip package manager

### Setup

1. Clone the repository:
```bash
cd gemscape
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
python app.py
```

The application will:
- Start the data ingestion service in the background
- Launch the Streamlit dashboard (accessible at http://localhost:8501)

## Usage

### Starting the Application

Simply run:
```bash
python app.py
```

This single command:
1. Starts the WebSocket data ingestion service
2. Launches the Streamlit dashboard
3. Begins collecting real-time market data

### Dashboard Pages

1. **Dashboard**: Real-time price charts and key metrics
2. **Analytics**: Advanced analytics including spread, correlation, regression, etc.
3. **Alerts**: Create and manage custom alerts
4. **Chatbot**: AI-powered trading assistant with Gemini LLM (requires API key setup)

### Creating Alerts

1. Navigate to the "Alerts" page
2. Select alert condition type (z-score, spread, correlation)
3. Set threshold value
4. Select symbol(s)
5. Click "Create Alert"

### Exporting Data

- Statistics tables have an "Export CSV" button
- Click to download data as CSV

## Configuration

Configuration is managed in `backend/config.py`:

- **Default Symbols**: Symbols to track by default
- **Timeframes**: Available resampling intervals (1s, 1m, 5m)
- **Update Intervals**: Real-time update frequencies
- **Database Path**: SQLite database location
- **Alert Thresholds**: Default alert values

## Analytics Explanations

### Spread Analysis
Spread is the price difference between two assets. Normalized spread divides by the first asset's price. Useful for pair trading strategies.

### Z-Score
Z-score measures how many standard deviations a value is from the mean. Used for mean-reversion strategies. Values > 2 or < -2 indicate potential mean-reversion opportunities.

### Hedge Ratio (Regression)
The hedge ratio (β) from regression indicates how many units of asset 2 to hold per unit of asset 1 for hedging. OLS is standard, Huber and Theil-Sen are robust to outliers.

### Correlation
Correlation measures the linear relationship between two assets. Values range from -1 to 1. High correlation (>0.7) suggests assets move together.

### ADF Test
Augmented Dickey-Fuller test checks if a time series is stationary. Stationary series are mean-reverting. P-value < 0.05 indicates stationarity.

### Kalman Filter
Kalman filter provides dynamic hedge ratio estimation that adapts to changing market conditions, unlike static OLS regression.

### Mean-Reversion Backtest
Simple strategy: enter when z-score > threshold (expecting reversion), exit when z-score crosses back toward zero. Backtest shows performance metrics.

## Extensibility

### Adding New Analytics

1. Create a new module in `backend/analytics/`
2. Inherit from `AnalyticsBase`
3. Implement the `compute()` method
4. Add visualization in `frontend/components/charts.py`
5. Integrate into `frontend/pages/analytics.py`

### Adding New Data Sources

1. Implement data source interface in `backend/data/`
2. Update `ingestion.py` to support new source
3. No changes needed to analytics or frontend

### Adding New Visualizations

1. Create chart function in `frontend/components/charts.py`
2. Use Plotly for interactive charts
3. Add to relevant page

## Project Structure

```
gemscape/
├── backend/
│   ├── data/           # Data ingestion and storage
│   ├── analytics/      # Analytics modules
│   ├── alerts/         # Alert system
│   ├── utils/          # Utilities
│   └── config.py       # Configuration
├── frontend/
│   ├── pages/          # Streamlit pages
│   ├── components/     # Reusable components
│   └── app.py          # Main Streamlit app
├── data/               # SQLite database (created at runtime)
├── static/             # Static files (HTML reference)
├── tests/              # Unit tests
├── app.py              # Main entry point
└── requirements.txt    # Dependencies
```

## Design Decisions

1. **SQLite**: Chosen for simplicity and single-user deployment. Easy to migrate to TimescaleDB for production.

2. **Streamlit**: Rapid development with built-in real-time capabilities. Python-native, no separate frontend/backend needed.

3. **Modular Analytics**: Each analytics module is independent, making it easy to add new ones without breaking existing code.

4. **Interface-based Design**: Clean abstractions allow swapping implementations (e.g., different data sources).

5. **Threading**: Background thread for ingestion, Streamlit handles UI updates. Simple and effective for local deployment.

## Troubleshooting

### No Data Appearing
- Check that WebSocket connection is established (check logs)
- Verify symbols are being tracked (check database)
- Ensure Binance API is accessible

### Charts Not Updating
- Refresh the page
- Check that data ingestion is running
- Verify time range selection

### Database Errors
- Ensure write permissions in `data/` directory
- Check disk space
- Restart application if database is locked

## Performance Considerations

- Database writes are batched for performance
- Indexes on (symbol, timestamp) for fast queries
- Resampling reduces data volume for visualization
- Consider TimescaleDB for larger datasets (>1M rows)

## Future Enhancements

- Support for historical CSV upload
- Additional analytics (cointegration, Granger causality)
- More sophisticated backtesting
- Email/SMS alert notifications
- Multi-exchange support
- Real-time order book analysis

## License

This project is provided as-is for evaluation purposes.

## Contact

For questions or issues, please refer to the project documentation or create an issue in the repository.

