# Quick Start Guide

## Installation

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

## Running the Application

### Option 1: Using Python directly
```bash
python app.py
```

### Option 2: Using the run script
```bash
./run.sh
```

### Option 3: Run Streamlit separately (for development)
In one terminal:
```bash
# Start ingestion (optional - can run separately)
python -c "from backend.data.ingestion import DataIngestionService; s = DataIngestionService(); s.start(); import time; time.sleep(3600)"
```

In another terminal:
```bash
streamlit run frontend/app.py
```

## First Steps

1. **Wait for data collection**: The application will start collecting data automatically. Wait 1-2 minutes for initial data.

2. **View Dashboard**: Navigate to http://localhost:8501
   - Select symbols from the dropdown
   - Choose timeframe (1s, 1m, 5m)
   - View real-time price charts

3. **Explore Analytics**: Click on "Analytics" in the sidebar
   - Try spread analysis between two symbols
   - View correlation matrices
   - Run regression for hedge ratio

4. **Set up Alerts**: Go to "Alerts" page
   - Create a z-score alert (e.g., threshold = 2.0)
   - Monitor alert status

## Default Symbols

The application tracks these symbols by default:
- BTCUSDT
- ETHUSDT
- BNBUSDT
- ADAUSDT
- SOLUSDT

You can modify this in `backend/config.py`.

## Troubleshooting

### No data appearing
- Check console logs for WebSocket connection status
- Verify internet connection
- Ensure Binance API is accessible
- Wait a few minutes for data to accumulate

### Database locked error
- Stop the application
- Delete `data/tick_data.db` if corrupted
- Restart the application

### Charts not updating
- Click the refresh button
- Check that data ingestion is running
- Verify symbols are selected

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- Review [CHATGPT_USAGE.md](CHATGPT_USAGE.md) for AI usage transparency

## Support

For issues or questions, refer to the main README.md file.

