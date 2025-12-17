"""Alerts page - Alert management and monitoring."""
import streamlit as st
import pandas as pd
import time
from pathlib import Path
import sys

# Add root directory to path (parent.parent from frontend/pages/ = root)
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.shared_init import initialize_services
from backend.alerts.engine import AlertEngine, Alert
from backend.analytics.spread import SpreadAnalytics
from backend.analytics.zscore import ZScoreAnalytics
from backend.analytics.correlation import CorrelationAnalytics
from frontend.components.controls import (
    alert_condition_selector, alert_threshold_input
)
from frontend.components.ui_common import render_page_header
from backend.utils.timezone import format_ist_time

# Page configuration
st.set_page_config(
    page_title="Alerts - Quant Trading Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared services
initialize_services()

# Page content
render_page_header("Alerts Management")

# Initialize alert engine
if 'alert_engine' not in st.session_state:
    st.session_state.alert_engine = AlertEngine()

alert_engine = st.session_state.alert_engine
storage = st.session_state.storage
available_symbols = storage.get_symbols()

# Tab navigation
tab1, tab2 = st.tabs(["Manage Alerts", "Alert History"])

with tab1:
    st.header("Create New Alert")
    
    condition_type = alert_condition_selector(key="new_alert_condition")
    threshold = alert_threshold_input(default=2.0, key="new_alert_threshold")
    
    if condition_type == "zscore":
        if available_symbols:
            symbol = st.selectbox("Symbol", available_symbols, key="new_alert_symbol")
            symbol2 = None
        else:
            st.warning("No symbols available")
            symbol = None
            symbol2 = None
    elif condition_type == "spread":
        if len(available_symbols) >= 2:
            col1, col2 = st.columns(2)
            with col1:
                symbol = st.selectbox("Symbol 1", available_symbols, key="new_alert_sym1")
            with col2:
                symbol2 = st.selectbox("Symbol 2", available_symbols,
                                       index=min(1, len(available_symbols)-1),
                                       key="new_alert_sym2")
        else:
            st.warning("Need at least 2 symbols for spread alerts")
            symbol = None
            symbol2 = None
    elif condition_type == "correlation":
        if len(available_symbols) >= 2:
            col1, col2 = st.columns(2)
            with col1:
                symbol = st.selectbox("Symbol 1", available_symbols, key="new_alert_sym1_corr")
            with col2:
                symbol2 = st.selectbox("Symbol 2", available_symbols,
                                     index=min(1, len(available_symbols)-1),
                                     key="new_alert_sym2_corr")
        else:
            st.warning("Need at least 2 symbols for correlation alerts")
            symbol = None
            symbol2 = None
    
    alert_name = st.text_input("Alert Name", key="new_alert_name")
    
    if st.button("Create Alert", key="create_alert"):
        if not alert_name:
            st.error("Please enter an alert name")
        elif not symbol:
            st.error("Please select a symbol")
        elif condition_type in ["spread", "correlation"] and not symbol2:
            st.error("Please select a second symbol")
        else:
            alert = Alert(
                name=alert_name,
                condition_type=condition_type,
                threshold=threshold,
                symbol=symbol,
                symbol2=symbol2
            )
            
            if alert_engine.add_alert(alert):
                st.success(f"Alert '{alert_name}' created successfully!")
                st.rerun()
            else:
                st.error("Alert name already exists")
    
    st.markdown("---")
    st.header("Existing Alerts")
    
    alerts = alert_engine.get_all_alerts()
    
    if not alerts:
        st.info("No alerts configured")
    else:
        for alert in alerts:
            with st.expander(f"{alert.name} ({'Enabled' if alert.enabled else 'Disabled'})"):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Condition:** {alert.condition_type}")
                    st.write(f"**Threshold:** {alert.threshold}")
                    st.write(f"**Symbol(s):** {alert.symbol}" + 
                            (f" / {alert.symbol2}" if alert.symbol2 else ""))
                    st.write(f"**Triggered:** {alert.trigger_count} times")
                    if alert.last_triggered:
                        last_triggered_str = format_ist_time(alert.last_triggered, '%Y-%m-%d %H:%M:%S')
                        st.write(f"**Last Triggered:** {last_triggered_str} IST")
                
                with col2:
                    if st.button("Toggle", key=f"toggle_{alert.name}"):
                        alert_engine.update_alert(alert.name, enabled=not alert.enabled)
                        st.rerun()
                    
                    if st.button("Delete", key=f"delete_{alert.name}"):
                        alert_engine.remove_alert(alert.name)
                        st.rerun()

with tab2:
    st.header("Alert History & Status")
    
    # Evaluate current alerts
    alerts = alert_engine.get_all_alerts()
    
    if not alerts:
        st.info("No alerts configured")
    else:
        st.subheader("Current Status")
        
        # Get recent data
        end_time = time.time()
        start_time = end_time - 3600  # Last hour
        
        triggered_alerts = []
        
        for alert in alerts:
            if not alert.enabled:
                continue
            
            try:
                if alert.condition_type == "zscore":
                    ticks = storage.get_ticks(symbol=alert.symbol, start_time=start_time)
                    if not ticks.empty:
                        # Compute spread for z-score (or use price)
                        zscore_analytics = ZScoreAnalytics()
                        zscore_data = ticks[['timestamp', 'price']].rename(columns={'price': 'value'})
                        zscore_stats = zscore_analytics.compute(zscore_data)
                        current_zscore = zscore_stats['current']
                        
                        triggered = alert_engine.evaluate_zscore(alert.symbol, current_zscore)
                        if triggered:
                            triggered_alerts.extend(triggered)
                
                elif alert.condition_type == "spread":
                    if alert.symbol2:
                        ticks1 = storage.get_ticks(symbol=alert.symbol, start_time=start_time)
                        ticks2 = storage.get_ticks(symbol=alert.symbol2, start_time=start_time)
                        
                        if not ticks1.empty and not ticks2.empty:
                            combined = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                            spread_analytics = SpreadAnalytics()
                            spread_ts = spread_analytics.compute_time_series(combined, alert.symbol, alert.symbol2)
                            
                            if not spread_ts.empty:
                                current_spread = spread_ts['spread'].iloc[-1]
                                triggered = alert_engine.evaluate_spread(
                                    alert.symbol, alert.symbol2, current_spread
                                )
                                if triggered:
                                    triggered_alerts.extend(triggered)
                
                elif alert.condition_type == "correlation":
                    if alert.symbol2:
                        ticks1 = storage.get_ticks(symbol=alert.symbol, start_time=start_time)
                        ticks2 = storage.get_ticks(symbol=alert.symbol2, start_time=start_time)
                        
                        if not ticks1.empty and not ticks2.empty:
                            combined = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                            corr_analytics = CorrelationAnalytics()
                            corr_result = corr_analytics.compute_pair(combined, alert.symbol, alert.symbol2)
                            
                            current_corr = corr_result.get('overall_correlation', 0)
                            triggered = alert_engine.evaluate_correlation(
                                alert.symbol, alert.symbol2, current_corr
                            )
                            if triggered:
                                triggered_alerts.extend(triggered)
            except Exception as e:
                st.error(f"Unable to evaluate alert '{alert.name}'. Please check data availability.")
        
        if triggered_alerts:
            st.warning(f"{len(triggered_alerts)} alert(s) triggered!")
            for alert in triggered_alerts:
                st.error(f"**{alert.name}** triggered at {alert.last_triggered}")
        else:
            st.success("No alerts triggered")
        
        # Alert summary table
        alert_data = []
        for alert in alerts:
            alert_data.append({
                'Name': alert.name,
                'Condition': alert.condition_type,
                'Threshold': alert.threshold,
                'Status': 'Enabled' if alert.enabled else 'Disabled',
                'Triggered': alert.trigger_count,
                'Last Triggered': format_ist_time(alert.last_triggered, '%Y-%m-%d %H:%M:%S') + ' IST' if alert.last_triggered else 'Never'
            })
        
        if alert_data:
            st.subheader("Alert Summary")
            st.dataframe(pd.DataFrame(alert_data), use_container_width=True)

