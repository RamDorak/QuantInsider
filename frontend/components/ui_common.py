"""Common UI components for consistent interface."""
import streamlit as st
import time
from typing import Optional
from backend.data.storage import TickStorage

def render_no_data_state(
    storage: TickStorage,
    ingestion_running: bool = False,
    show_refresh: bool = True
):
    """Render a unified 'no data' state component.
    
    Args:
        storage: TickStorage instance
        ingestion_running: Whether ingestion service is running
        show_refresh: Whether to show refresh button
    """
    st.info("**Collecting data...** Please wait a moment for the first data points to arrive.")
    
    # Compact status display
    col1, col2 = st.columns(2)
    with col1:
        if ingestion_running:
            st.success("Service running")
        else:
            st.error("Service stopped")
    
    with col2:
        try:
            time_range = storage.get_time_range()
            if time_range[0] is not None:
                st.caption("Database ready")
            else:
                st.caption("Initializing...")
        except Exception:
            st.caption("Checking...")
    
    if show_refresh:
        if st.button("🔄", help="Refresh data", use_container_width=True):
            st.rerun()

def render_status_indicator(ingestion_running: bool) -> str:
    """Render status indicator text.
    
    Args:
        ingestion_running: Whether ingestion is running
        
    Returns:
        Status text
    """
    return "Running" if ingestion_running else "Stopped"

def render_page_header(title: str, icon: str = ""):
    """Render standardized page header.
    
    Args:
        title: Page title
        icon: Optional icon emoji
    """
    if icon:
        st.title(f"{icon} {title}")
    else:
        st.title(title)
    
    # Add subtle divider
    st.markdown("---")

def get_ingestion_status():
    """Get ingestion service status.
    
    Returns:
        Tuple of (is_running, service_instance)
    """
    if 'ingestion_service' in st.session_state:
        service = st.session_state.ingestion_service
        return (service.is_running(), service)
    return (False, None)

def render_sidebar_stats(storage: TickStorage):
    """Render quick stats in sidebar.
    
    Args:
        storage: TickStorage instance
    """
    symbols = storage.get_symbols()
    symbol_count = len(symbols) if symbols else 0
    
    if symbol_count > 0:
        try:
            time_range = storage.get_time_range()
            if time_range[1]:
                from backend.utils.timezone import utc_to_ist
                last_update = utc_to_ist(time_range[1])
                st.sidebar.caption(f"{symbol_count} symbols")
                st.sidebar.caption(f"Updated: {last_update.strftime('%H:%M:%S')} IST")
        except Exception:
            st.sidebar.caption(f"{symbol_count} symbols")
    else:
        st.sidebar.caption("No data yet")

