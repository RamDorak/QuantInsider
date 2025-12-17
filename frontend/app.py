"""Main Streamlit application - Landing page."""
import streamlit as st
from pathlib import Path
import sys

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not installed, skip

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from frontend.shared_init import initialize_services

# Page configuration
st.set_page_config(
    page_title="QuantInsider",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared services
initialize_services()

# Landing page content
st.title("QuantInsider")
st.markdown("---")

st.markdown("""
### Welcome to QuantInsider

This application provides real-time market data analytics with advanced quantitative tools.

**Navigate using the sidebar** to access:
- **Dashboard**: Real-time price charts and key metrics
- **Analytics**: Advanced analytics including spread, correlation, and more
- **Alerts**: Create and manage custom trading alerts
- **Chatbot**: AI-powered trading assistant with Gemini LLM

### Features
- Live price tracking from Binance
- Spread & z-score analysis
- Correlation matrices
- Kalman filter dynamic hedge estimation
- ADF stationarity tests
- Mean-reversion backtesting
- Custom alert system

### Getting Started
1. Wait for data collection to begin (check sidebar status)
2. Navigate to Dashboard to view price charts
3. Explore Analytics for advanced metrics
4. Set up Alerts for automated notifications
""")

st.info("**Tip**: Use the sidebar navigation to switch between pages. Each page has its own URL for easy bookmarking.")
