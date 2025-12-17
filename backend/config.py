"""Configuration management for the application."""
import os
from pathlib import Path
from typing import List

# Base directory
BASE_DIR = Path(__file__).parent.parent

# Database configuration
DB_DIR = BASE_DIR / "data"
DB_PATH = DB_DIR / "tick_data.db"
DB_DIR.mkdir(exist_ok=True)

# WebSocket configuration
BINANCE_WS_BASE_URL = "wss://stream.binance.com:9443/ws/"
BINANCE_WS_STREAM_URL = "wss://stream.binance.com:9443/stream"
# SSL verification: Set to False to disable SSL certificate verification
# (Useful for corporate proxies/firewalls with self-signed certificates)
WS_SSL_VERIFY = os.getenv("WS_SSL_VERIFY", "False").lower() == "true"

# Default symbols to track
DEFAULT_SYMBOLS: List[str] = [
    "btcusdt",
    "ethusdt",
    "bnbusdt",
    "adausdt",
    "solusdt",
]

# Timeframe options
TIMEFRAMES = {
    "1s": "1 second",
    "1m": "1 minute",
    "5m": "5 minutes",
}

# Analytics configuration
DEFAULT_ROLLING_WINDOW = 60  # Default rolling window in seconds
ZSCORE_LOOKBACK = 100  # Default lookback for z-score calculation
CORRELATION_WINDOW = 300  # Default window for correlation (seconds)

# Real-time update intervals
TICK_UPDATE_INTERVAL_MS = 500  # Update tick-based analytics every 500ms
RESAMPLED_UPDATE_INTERVAL_SEC = 300  # Update resampled analytics every 5 minutes

# Frontend auto-refresh configuration
AUTO_REFRESH_ENABLED = os.getenv("AUTO_REFRESH_ENABLED", "True").lower() == "true"
AUTO_REFRESH_INTERVAL_SEC = int(os.getenv("AUTO_REFRESH_INTERVAL_SEC", "5"))  # Default 5 seconds

# Alert configuration
DEFAULT_ALERT_THRESHOLDS = {
    "zscore": 2.0,
    "spread": 0.05,  # 5% spread threshold
    "correlation": 0.7,
}

# Logging configuration
LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

# Data ingestion configuration
BATCH_SIZE = 100  # Number of ticks to batch before writing to DB
BATCH_INTERVAL_SEC = 5  # Maximum time to wait before flushing batch

# Export configuration
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(exist_ok=True)

# Gemini LLM Chatbot configuration
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
CHAT_HISTORY_LIMIT = int(os.getenv("CHAT_HISTORY_LIMIT", "10"))

