"""Analytics page - Advanced analytics including spread, correlation, regression, etc."""
import streamlit as st
import pandas as pd
import time
from pathlib import Path
import sys

# Add root directory to path (parent.parent from frontend/pages/ = root)
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from frontend.shared_init import initialize_services
from backend.analytics.spread import SpreadAnalytics
from backend.analytics.zscore import ZScoreAnalytics
from backend.analytics.regression import RegressionAnalytics
from backend.analytics.correlation import CorrelationAnalytics
from backend.analytics.adf_test import ADFTest
from backend.analytics.kalman import KalmanFilterHedgeRatio
from backend.analytics.backtest import MeanReversionBacktest
from frontend.components.charts import (
    plot_spread_zscore, plot_correlation_heatmap, plot_regression,
    plot_kalman_hedge_ratio
)
from frontend.components.controls import (
    symbol_selector, rolling_window_selector,
    regression_method_selector, zscore_threshold_input
)
from frontend.components.stats_table import display_stats_table, display_summary_stats
from frontend.components.ui_common import render_no_data_state, get_ingestion_status, render_page_header
from frontend.components.refresh import render_refresh_button, render_auto_refresh_status

# Page configuration
st.set_page_config(
    page_title="Analytics - Quant Trading Analytics",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize shared services
initialize_services()

# Page content
render_page_header("Advanced Analytics")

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
    
    # Tab navigation
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "Spread & Z-Score",
        "Correlation",
        "Regression",
        "Kalman Filter",
        "ADF Test",
        "Backtest"
    ])
    
    # Get recent data
    end_time = time.time()
    start_time = end_time - 3600  # Last hour
    
    with tab1:
        st.header("Spread & Z-Score Analysis")
        
        col1, col2 = st.columns(2)
        with col1:
            symbol1 = st.selectbox("Symbol 1", available_symbols, key="spread_sym1")
        with col2:
            symbol2 = st.selectbox("Symbol 2", available_symbols, 
                                  index=min(1, len(available_symbols)-1) if len(available_symbols) > 1 else 0,
                                  key="spread_sym2")
        
        if symbol1 == symbol2:
            st.info("Please select different symbols for comparison")
        else:
            # Get data
            ticks1 = storage.get_ticks(symbol=symbol1, start_time=start_time)
            ticks2 = storage.get_ticks(symbol=symbol2, start_time=start_time)
            
            if not ticks1.empty and not ticks2.empty:
                # Combine data
                all_ticks = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                
                # Spread analytics
                spread_analytics = SpreadAnalytics()
                try:
                    spread_stats = spread_analytics.compute(all_ticks, symbol1, symbol2, normalize=True)
                    spread_ts = spread_analytics.compute_time_series(all_ticks, symbol1, symbol2, normalize=True)
                    
                    # Z-score analytics
                    zscore_analytics = ZScoreAnalytics()
                    # Use enhanced compute() method with value_col parameter
                    zscore_stats = zscore_analytics.compute(spread_ts, lookback=100, value_col='spread')
                    zscore_ts = zscore_analytics.compute_time_series(spread_ts, lookback=100, value_col='spread')
                    
                    # Plot
                    fig = plot_spread_zscore(spread_ts, zscore_ts, symbol1, symbol2)
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # Display stats
                    col1, col2 = st.columns(2)
                    with col1:
                        st.subheader("Spread Statistics")
                        display_summary_stats(spread_stats)
                    with col2:
                        st.subheader("Z-Score Statistics")
                        display_summary_stats(zscore_stats)
                    
                    # Export table
                    if not spread_ts.empty and not zscore_ts.empty:
                        merged = pd.merge(spread_ts, zscore_ts[['timestamp', 'zscore']], on='timestamp', how='inner')
                        display_stats_table(merged, "Spread & Z-Score Time Series", "spread_zscore")
                except Exception:
                    st.error("Unable to compute spread/z-score. Please check data availability.")
    
    with tab2:
        st.header("Correlation Analysis")
        
        selected_symbols = symbol_selector(available_symbols, default_symbols=available_symbols[:5], key="corr_symbols")
        window = rolling_window_selector(default=300, key="corr_window")
        
        if len(selected_symbols) >= 2:
            # Get data for all symbols
            all_data = []
            for symbol in selected_symbols:
                ticks = storage.get_ticks(symbol=symbol, start_time=start_time)
                if not ticks.empty:
                    all_data.append(ticks)
            
            if all_data:
                combined_data = pd.concat(all_data).sort_values('timestamp')
                
                # Correlation matrix
                corr_analytics = CorrelationAnalytics()
                try:
                    corr_matrix = corr_analytics.compute_matrix(combined_data, selected_symbols, window=window)
                    
                    if not corr_matrix.empty:
                        fig = plot_correlation_heatmap(corr_matrix)
                        st.plotly_chart(fig, use_container_width=True)
                        
                        # Display matrix as table
                        st.subheader("Correlation Matrix")
                        st.dataframe(corr_matrix, use_container_width=True)
                        
                        # Pair-wise correlation
                        if len(selected_symbols) >= 2:
                            st.subheader("Pair-wise Correlation")
                            sym1_pair = st.selectbox("Symbol 1", selected_symbols, key="pair_sym1")
                            sym2_pair = st.selectbox("Symbol 2", selected_symbols, 
                                                     index=min(1, len(selected_symbols)-1),
                                                     key="pair_sym2")
                            
                            if sym1_pair != sym2_pair:
                                pair_corr = corr_analytics.compute_pair(combined_data, sym1_pair, sym2_pair, window=window)
                                display_summary_stats(pair_corr)
                except Exception:
                    st.error("Unable to compute correlation. Please check data availability.")
    
    with tab3:
        st.header("Regression Analysis (Hedge Ratio)")
        
        col1, col2 = st.columns(2)
        with col1:
            sym1_reg = st.selectbox("Symbol 1 (Independent)", available_symbols, key="reg_sym1")
        with col2:
            sym2_reg = st.selectbox("Symbol 2 (Dependent)", available_symbols,
                                   index=min(1, len(available_symbols)-1),
                                   key="reg_sym2")
        
        method = regression_method_selector(default="ols", key="reg_method")
        
        if sym1_reg != sym2_reg:
            ticks1 = storage.get_ticks(symbol=sym1_reg, start_time=start_time)
            ticks2 = storage.get_ticks(symbol=sym2_reg, start_time=start_time)
            
            if not ticks1.empty and not ticks2.empty:
                combined = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                
                reg_analytics = RegressionAnalytics()
                try:
                    result = reg_analytics.compute(combined, sym1_reg, sym2_reg, method=method)
                    
                    # Display results
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Hedge Ratio (β)", f"{result['beta']:.4f}")
                    with col2:
                        st.metric("Intercept (α)", f"{result['alpha']:.4f}")
                    with col3:
                        st.metric("R²", f"{result['r2']:.4f}")
                    with col4:
                        st.metric("P-value", f"{result.get('pvalue', 0):.4f}")
                    
                    # Regression plot
                    merged = pd.merge_asof(
                        ticks1[['timestamp', 'price']].rename(columns={'price': 'price1'}),
                        ticks2[['timestamp', 'price']].rename(columns={'price': 'price2'}),
                        on='timestamp',
                        direction='nearest',
                        tolerance=pd.Timedelta(seconds=1)
                    )
                    
                    if not merged.empty:
                        fig = plot_regression(
                            merged['price1'],
                            merged['price2'],
                            result['beta'],
                            result['alpha'],
                            sym1_reg,
                            sym2_reg
                        )
                        st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.error("Unable to compute regression. Please check data availability.")
    
    with tab4:
        st.header("Kalman Filter Hedge Ratio")
        
        col1, col2 = st.columns(2)
        with col1:
            sym1_kf = st.selectbox("Symbol 1", available_symbols, key="kf_sym1")
        with col2:
            sym2_kf = st.selectbox("Symbol 2", available_symbols,
                                 index=min(1, len(available_symbols)-1),
                                 key="kf_sym2")
        
        if sym1_kf != sym2_kf:
            ticks1 = storage.get_ticks(symbol=sym1_kf, start_time=start_time)
            ticks2 = storage.get_ticks(symbol=sym2_kf, start_time=start_time)
            
            if not ticks1.empty and not ticks2.empty:
                combined = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                
                kalman = KalmanFilterHedgeRatio()
                try:
                    result = kalman.compute(combined, sym1_kf, sym2_kf)
                    
                    st.metric("Current Hedge Ratio", f"{result['current_hedge_ratio']:.4f}")
                    st.metric("Mean Hedge Ratio", f"{result['mean_hedge_ratio']:.4f}")
                    st.metric("Std Dev", f"{result['std_hedge_ratio']:.4f}")
                    
                    # Plot time series
                    ts_df = pd.DataFrame(result['time_series'])
                    ts_df['timestamp'] = pd.to_datetime(ts_df['timestamp'])
                    
                    fig = plot_kalman_hedge_ratio(ts_df, sym1_kf, sym2_kf)
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.error("Unable to compute Kalman filter. Please check data availability.")
    
    with tab5:
        st.header("Augmented Dickey-Fuller Test (Stationarity)")
        
        symbol_adf = st.selectbox("Symbol", available_symbols, key="adf_symbol")
        regression_type = st.selectbox("Regression Type", ["c", "ct", "nc"], key="adf_reg")
        
        ticks = storage.get_ticks(symbol=symbol_adf, start_time=start_time)
        
        if not ticks.empty:
            # Use spread or price
            use_spread = st.checkbox("Test Spread (requires second symbol)", key="adf_use_spread")
            
            if use_spread:
                sym2_adf = st.selectbox("Symbol 2", available_symbols, key="adf_sym2")
                if sym2_adf != symbol_adf:
                    ticks2 = storage.get_ticks(symbol=sym2_adf, start_time=start_time)
                    if not ticks2.empty:
                        combined = pd.concat([ticks, ticks2]).sort_values('timestamp')
                        spread_analytics = SpreadAnalytics()
                        spread_ts = spread_analytics.compute_time_series(combined, symbol_adf, sym2_adf, normalize=True)
                        test_data = spread_ts[['timestamp', 'spread']].rename(columns={'spread': 'value'})
                    else:
                        test_data = None
                else:
                    test_data = None
            else:
                test_data = ticks[['timestamp', 'price']].rename(columns={'price': 'value'})
            
            if test_data is not None and not test_data.empty:
                adf_test = ADFTest()
                try:
                    result = adf_test.compute(test_data, regression=regression_type)
                    
                    # Display results
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("ADF Statistic", f"{result['adf_statistic']:.4f}")
                        st.metric("P-value", f"{result['pvalue']:.4f}")
                        st.metric("Is Stationary", "Yes" if result['is_stationary'] else "No")
                    with col2:
                        st.subheader("Critical Values")
                        for level, value in result['critical_values'].items():
                            st.metric(f"{level}", f"{value:.4f}")
                    
                    st.info("A p-value < 0.05 suggests the series is stationary.")
                except Exception:
                    st.error("Unable to perform ADF test. Please ensure sufficient data is available.")
    
    with tab6:
        st.header("Mean-Reversion Backtest")
        
        symbol_backtest = st.selectbox("Symbol (for spread backtest)", available_symbols, key="backtest_symbol")
        sym2_backtest = st.selectbox("Symbol 2", available_symbols,
                                    index=min(1, len(available_symbols)-1),
                                    key="backtest_sym2")
        
        entry_threshold = zscore_threshold_input(default=2.0, key="backtest_entry")
        exit_threshold = st.number_input("Exit Threshold", value=0.0, key="backtest_exit")
        lookback = st.slider("Lookback Window", 50, 500, 100, key="backtest_lookback")
        
        if symbol_backtest != sym2_backtest:
            ticks1 = storage.get_ticks(symbol=symbol_backtest, start_time=start_time)
            ticks2 = storage.get_ticks(symbol=sym2_backtest, start_time=start_time)
            
            if not ticks1.empty and not ticks2.empty:
                combined = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                
                # Compute spread
                spread_analytics = SpreadAnalytics()
                spread_ts = spread_analytics.compute_time_series(combined, symbol_backtest, sym2_backtest, normalize=True)
                
                if not spread_ts.empty:
                    test_data = spread_ts[['timestamp', 'spread']].rename(columns={'spread': 'value'})
                    
                    backtest = MeanReversionBacktest()
                    try:
                        result = backtest.compute(test_data, entry_threshold, exit_threshold, lookback)
                        
                        # Display results
                        col1, col2, col3, col4 = st.columns(4)
                        with col1:
                            st.metric("Total Trades", result['num_trades'])
                        with col2:
                            st.metric("Win Rate", f"{result['win_rate']*100:.1f}%")
                        with col3:
                            st.metric("Total P&L", f"{result['total_pnl']:.4f}")
                        with col4:
                            st.metric("Sharpe Ratio", f"{result['sharpe_ratio']:.2f}")
                        
                        # Trades table
                        if result['trades']:
                            trades_df = pd.DataFrame(result['trades'])
                            st.subheader("Trade History")
                            st.dataframe(trades_df, use_container_width=True)
                    except Exception:
                        st.error("Unable to run backtest. Please check data availability.")

