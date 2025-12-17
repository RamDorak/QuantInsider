"""Timeframe resampling utilities."""
import pandas as pd
import numpy as np
from typing import Literal
from datetime import timedelta

Timeframe = Literal["1s", "1m", "5m"]

def resample_ticks(
    df: pd.DataFrame,
    timeframe: Timeframe,
    timestamp_col: str = "timestamp",
    price_col: str = "price",
    quantity_col: str = "quantity"
) -> pd.DataFrame:
    """Resample tick data to specified timeframe with OHLCV aggregation.
    
    Args:
        df: DataFrame with tick data (must have timestamp, price, quantity columns)
        timeframe: Target timeframe ("1s", "1m", "5m")
        timestamp_col: Name of timestamp column
        price_col: Name of price column
        quantity_col: Name of quantity column
        
    Returns:
        DataFrame with OHLCV data resampled to specified timeframe
    """
    if df.empty:
        return pd.DataFrame()
    
    # Ensure timestamp is datetime and set as index
    df = df.copy()
    df[timestamp_col] = pd.to_datetime(df[timestamp_col])
    df.set_index(timestamp_col, inplace=True)
    
    # Map timeframe to pandas frequency
    freq_map = {
        "1s": "1S",
        "1m": "1T",
        "5m": "5T",
    }
    freq = freq_map.get(timeframe, "1T")
    
    # Resample with OHLCV aggregation
    ohlcv = df.groupby(df.index.floor(freq)).agg({
        price_col: ['first', 'max', 'min', 'last'],
        quantity_col: 'sum'
    })
    
    # Flatten column names
    ohlcv.columns = ['open', 'high', 'low', 'close', 'volume']
    ohlcv.reset_index(inplace=True)
    ohlcv.rename(columns={timestamp_col: 'timestamp'}, inplace=True)
    
    # Remove any rows with NaN values (incomplete periods)
    ohlcv.dropna(inplace=True)
    
    return ohlcv

def aggregate_volume(df: pd.DataFrame, timeframe: Timeframe) -> pd.Series:
    """Aggregate volume by timeframe.
    
    Args:
        df: DataFrame with tick data
        timeframe: Target timeframe
        
    Returns:
        Series with aggregated volume indexed by timestamp
    """
    if df.empty or 'quantity' not in df.columns:
        return pd.Series(dtype=float)
    
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.set_index('timestamp', inplace=True)
    
    freq_map = {
        "1s": "1S",
        "1m": "1T",
        "5m": "5T",
    }
    freq = freq_map.get(timeframe, "1T")
    
    volume = df['quantity'].resample(freq).sum()
    return volume

def calculate_vwap(df: pd.DataFrame, timeframe: Timeframe = "1m") -> pd.Series:
    """Calculate Volume Weighted Average Price (VWAP) for specified timeframe.
    
    Args:
        df: DataFrame with tick data (timestamp, price, quantity)
        timeframe: Timeframe for VWAP calculation
        
    Returns:
        Series with VWAP values indexed by timestamp
    """
    if df.empty:
        return pd.Series(dtype=float)
    
    df = df.copy()
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    df.set_index('timestamp', inplace=True)
    
    freq_map = {
        "1s": "1S",
        "1m": "1T",
        "5m": "5T",
    }
    freq = freq_map.get(timeframe, "1T")
    
    # Calculate price * volume for each tick
    df['pv'] = df['price'] * df['quantity']
    
    # Resample: sum of (price * volume) / sum of volume
    vwap = df['pv'].resample(freq).sum() / df['quantity'].resample(freq).sum()
    
    return vwap

