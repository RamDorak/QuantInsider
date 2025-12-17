"""Dashboard page - Real-time price charts and key metrics."""
import streamlit as st
import time
from pathlib import Path
import sys

# Add root directory to path (parent.parent from frontend/pages/ = root)
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.shared_init import initialize_services
from backend.analytics.price_stats import PriceStats
from backend.utils.resampling import resample_ticks
from backend.utils.logger import logger
from frontend.components.charts import plot_price_chart, plot_volume, plot_candlestick
from frontend.components.controls import symbol_selector, timeframe_selector
from frontend.components.stats_table import display_summary_stats
from frontend.components.ui_common import render_no_data_state, get_ingestion_status, render_page_header
from frontend.components.refresh import render_refresh_button, render_auto_refresh_status

# Page configuration
st.set_page_config(
    page_title="Dashboard - Quant Trading Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared services
initialize_services()

# Page content
render_page_header("Trading Analytics Dashboard")

storage = st.session_state.storage
ingestion_running, _ = get_ingestion_status()

# Get available symbols
available_symbols = storage.get_symbols()

if not available_symbols:
    render_no_data_state(storage, ingestion_running)
else:
    # Refresh button with icon and auto-refresh
    render_refresh_button()
    render_auto_refresh_status()
    
    # Controls
    col1, col2 = st.columns(2)
    
    with col1:
        selected_symbols = symbol_selector(available_symbols, default_symbols=available_symbols[:3])
    
    with col2:
        timeframe = timeframe_selector(default="1m")
    
    if not selected_symbols:
        st.info("Please select at least one symbol to view data")
    else:
        # Get recent data (last hour)
        end_time = time.time()
        start_time = end_time - 3600  # Last hour
        
        # Display price charts for each symbol
        for symbol in selected_symbols:
            st.markdown("---")
            
            # Get tick data
            ticks = storage.get_ticks(symbol=symbol, start_time=start_time)
            
            if ticks.empty:
                st.info(f"No data available for {symbol.upper()}")
                continue
            
            # Resample if needed
            if timeframe != "1s":
                ohlcv = resample_ticks(ticks, timeframe)
                if not ohlcv.empty:
                    # Candlestick chart
                    fig_candle = plot_candlestick(ohlcv, symbol, f"{symbol.upper()} - {timeframe}")
                    st.plotly_chart(fig_candle, use_container_width=True)
                    
                    # Volume chart
                    if 'volume' in ohlcv.columns:
                        volume_data = ohlcv[['timestamp', 'volume']]
                        fig_volume = plot_volume(volume_data, symbol)
                        st.plotly_chart(fig_volume, use_container_width=True)
            else:
                # Line chart for tick data
                fig = plot_price_chart(ticks, symbol, timeframe)
                st.plotly_chart(fig, use_container_width=True)
            
            # Price statistics
            price_stats = PriceStats()
            try:
                stats = price_stats.compute(ticks, timeframe=timeframe)
                
                # Display key metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Current Price", f"${stats.get('mean', 0):,.2f}")
                with col2:
                    st.metric("24h High", f"${stats.get('max', 0):,.2f}")
                with col3:
                    st.metric("24h Low", f"${stats.get('min', 0):,.2f}")
                with col4:
                    st.metric("Std Dev", f"${stats.get('std', 0):,.2f}")
                
                # Detailed stats
                with st.expander(f"Detailed Statistics for {symbol.upper()}"):
                    display_summary_stats(stats)
            except Exception as e:
                st.error("Unable to compute statistics. Please try again.")
                logger.error(f"Error computing statistics: {e}")

