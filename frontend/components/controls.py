"""UI control components."""
import streamlit as st
from typing import List, Optional
from backend.config import TIMEFRAMES, DEFAULT_SYMBOLS

def symbol_selector(
    available_symbols: List[str],
    default_symbols: Optional[List[str]] = None,
    key: str = "symbol_selector"
) -> List[str]:
    """Multi-select symbol selector.
    
    Args:
        available_symbols: List of available symbols
        default_symbols: Default selected symbols
        key: Streamlit widget key
        
    Returns:
        List of selected symbols
    """
    default = default_symbols or DEFAULT_SYMBOLS[:2]
    
    selected = st.multiselect(
        "Select Symbols",
        options=available_symbols,
        default=default,
        key=key
    )
    
    return selected

def timeframe_selector(
    default: str = "1m",
    key: str = "timeframe_selector"
) -> str:
    """Timeframe selector.
    
    Args:
        default: Default timeframe
        key: Streamlit widget key
        
    Returns:
        Selected timeframe
    """
    timeframe = st.selectbox(
        "Timeframe",
        options=list(TIMEFRAMES.keys()),
        index=list(TIMEFRAMES.keys()).index(default) if default in TIMEFRAMES else 1,
        format_func=lambda x: TIMEFRAMES[x],
        key=key
    )
    
    return timeframe

def rolling_window_selector(
    default: int = 60,
    min_value: int = 10,
    max_value: int = 3600,
    step: int = 10,
    key: str = "rolling_window"
) -> int:
    """Rolling window size selector.
    
    Args:
        default: Default window size in seconds
        min_value: Minimum value
        max_value: Maximum value
        step: Step size
        key: Streamlit widget key
        
    Returns:
        Selected window size in seconds
    """
    window = st.slider(
        "Rolling Window (seconds)",
        min_value=min_value,
        max_value=max_value,
        value=default,
        step=step,
        key=key
    )
    
    return window

def regression_method_selector(
    default: str = "ols",
    key: str = "regression_method"
) -> str:
    """Regression method selector.
    
    Args:
        default: Default method
        key: Streamlit widget key
        
    Returns:
        Selected regression method
    """
    method = st.selectbox(
        "Regression Method",
        options=["ols", "huber", "theilsen"],
        index=["ols", "huber", "theilsen"].index(default) if default in ["ols", "huber", "theilsen"] else 0,
        key=key
    )
    
    return method

def zscore_threshold_input(
    default: float = 2.0,
    key: str = "zscore_threshold"
) -> float:
    """Z-score threshold input.
    
    Args:
        default: Default threshold
        key: Streamlit widget key
        
    Returns:
        Threshold value
    """
    threshold = st.number_input(
        "Z-Score Threshold",
        min_value=0.0,
        max_value=10.0,
        value=default,
        step=0.1,
        key=key
    )
    
    return threshold

def alert_condition_selector(
    key: str = "alert_condition"
) -> str:
    """Alert condition type selector.
    
    Args:
        key: Streamlit widget key
        
    Returns:
        Selected condition type
    """
    condition = st.selectbox(
        "Alert Condition",
        options=["zscore", "spread", "correlation"],
        key=key
    )
    
    return condition

def alert_threshold_input(
    default: float = 2.0,
    key: str = "alert_threshold"
) -> float:
    """Alert threshold input.
    
    Args:
        default: Default threshold
        key: Streamlit widget key
        
    Returns:
        Threshold value
    """
    threshold = st.number_input(
        "Threshold",
        min_value=0.0,
        max_value=100.0,
        value=default,
        step=0.1,
        key=key
    )
    
    return threshold

