"""Refresh component with auto-refresh and icon support."""
import streamlit as st
from backend.config import AUTO_REFRESH_ENABLED, AUTO_REFRESH_INTERVAL_SEC
from backend.utils.timezone import now_ist

def render_refresh_button(auto_refresh: bool = None, interval_sec: int = None, key: str = "refresh_btn"):
    """Render a refresh button with icon and optional auto-refresh indicator.
    
    Args:
        auto_refresh: Whether to show auto-refresh status (uses config if None)
        interval_sec: Auto-refresh interval in seconds (uses config if None)
        key: Unique key for the button
    """
    if auto_refresh is None:
        auto_refresh = AUTO_REFRESH_ENABLED
    if interval_sec is None:
        interval_sec = AUTO_REFRESH_INTERVAL_SEC
    
    col1, col2 = st.columns([1, 10])
    with col1:
        # Refresh icon button (using Unicode refresh symbol)
        help_text = f"Refresh data"
        if auto_refresh:
            help_text += f" (Auto-refresh: Every {interval_sec}s)"
        refresh_clicked = st.button("🔄", help=help_text, key=key)
        
        if refresh_clicked:
            # Store refresh timestamp in IST
            st.session_state[f'{key}_last_refresh'] = now_ist()
            st.rerun()
    
    # Auto-refresh using Streamlit's experimental rerun (if enabled)
    if auto_refresh:
        # Check if we should auto-refresh
        last_refresh = st.session_state.get(f'{key}_last_refresh')
        if last_refresh:
            elapsed = (now_ist() - last_refresh).total_seconds()
            if elapsed >= interval_sec:
                st.session_state[f'{key}_last_refresh'] = now_ist()
                st.rerun()

def render_auto_refresh_status(interval_sec: int = None, key: str = "refresh_btn"):
    """Display auto-refresh status indicator with last refresh time.
    
    Args:
        interval_sec: Auto-refresh interval in seconds (uses config if None)
        key: Key to track refresh timestamp
    """
    if interval_sec is None:
        interval_sec = AUTO_REFRESH_INTERVAL_SEC
    
    if AUTO_REFRESH_ENABLED:
        last_refresh = st.session_state.get(f'{key}_last_refresh')
        if last_refresh:
            time_str = last_refresh.strftime('%H:%M:%S')
            st.caption(f"Auto-refresh: Every {interval_sec}s | Last refresh: {time_str} IST")
        else:
            st.caption(f"Auto-refresh: Every {interval_sec}s")
