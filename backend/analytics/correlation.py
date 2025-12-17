"""Correlation analytics."""
import pandas as pd
import numpy as np
from typing import Dict, Any, List
from backend.analytics.base import AnalyticsBase
from backend.config import CORRELATION_WINDOW

class CorrelationAnalytics(AnalyticsBase):
    """Compute rolling and cross-correlation."""
    
    def __init__(self):
        super().__init__("Correlation Analytics")
    
    def compute_pair(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        window: int = CORRELATION_WINDOW,
        method: str = "pearson"
    ) -> Dict[str, Any]:
        """Compute correlation between two symbols.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol
            symbol2: Second symbol
            window: Rolling window size in seconds
            method: Correlation method ("pearson" or "spearman")
            
        Returns:
            Dictionary with correlation statistics
        """
        self.validate_data(data, ['timestamp', 'symbol', 'price'])
        
        df1 = data[data['symbol'] == symbol1.lower()].sort_values('timestamp')
        df2 = data[data['symbol'] == symbol2.lower()].sort_values('timestamp')
        
        if df1.empty or df2.empty:
            raise ValueError(f"Insufficient data for {symbol1} or {symbol2}")
        
        # Merge on timestamp
        merged = pd.merge_asof(
            df1[['timestamp', 'price']].rename(columns={'price': 'price1'}),
            df2[['timestamp', 'price']].rename(columns={'price': 'price2'}),
            on='timestamp',
            direction='nearest',
            tolerance=pd.Timedelta(seconds=1)
        )
        
        if len(merged) < 2:
            raise ValueError("Insufficient overlapping data")
        
        merged['timestamp'] = pd.to_datetime(merged['timestamp'])
        merged.set_index('timestamp', inplace=True)
        merged.sort_index(inplace=True)
        
        # Rolling correlation
        rolling_corr = merged['price1'].rolling(f'{window}S').corr(merged['price2'])
        
        # Overall correlation
        overall_corr = merged['price1'].corr(merged['price2'], method=method)
        
        return {
            'overall_correlation': float(overall_corr),
            'current_rolling_correlation': float(rolling_corr.iloc[-1]) if not rolling_corr.empty else None,
            'mean_rolling_correlation': float(rolling_corr.mean()) if not rolling_corr.empty else None,
            'window': window,
            'method': method,
            'n': len(merged),
        }
    
    def compute_matrix(
        self,
        data: pd.DataFrame,
        symbols: List[str],
        window: int = CORRELATION_WINDOW
    ) -> pd.DataFrame:
        """Compute correlation matrix for multiple symbols.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbols: List of symbols to include
            window: Rolling window size in seconds
            
        Returns:
            DataFrame with correlation matrix
        """
        self.validate_data(data, ['timestamp', 'symbol', 'price'])
        
        # Prepare data: pivot to wide format
        df = data[data['symbol'].isin([s.lower() for s in symbols])].copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Resample to common timestamps (1 second intervals)
        df.set_index('timestamp', inplace=True)
        prices = df.pivot_table(
            values='price',
            index='timestamp',
            columns='symbol',
            aggfunc='last'
        )
        
        # Forward fill missing values
        prices.ffill(inplace=True)
        prices.dropna(inplace=True)
        
        if prices.empty:
            return pd.DataFrame()
        
        # Compute correlation matrix
        corr_matrix = prices.corr()
        
        return corr_matrix
    
    def compute_rolling_time_series(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        window: int = CORRELATION_WINDOW
    ) -> pd.DataFrame:
        """Compute rolling correlation time series.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol
            symbol2: Second symbol
            window: Rolling window size in seconds
            
        Returns:
            DataFrame with timestamp and correlation columns
        """
        self.validate_data(data, ['timestamp', 'symbol', 'price'])
        
        df1 = data[data['symbol'] == symbol1.lower()].sort_values('timestamp')
        df2 = data[data['symbol'] == symbol2.lower()].sort_values('timestamp')
        
        if df1.empty or df2.empty:
            return pd.DataFrame()
        
        merged = pd.merge_asof(
            df1[['timestamp', 'price']].rename(columns={'price': 'price1'}),
            df2[['timestamp', 'price']].rename(columns={'price': 'price2'}),
            on='timestamp',
            direction='nearest',
            tolerance=pd.Timedelta(seconds=1)
        )
        
        merged['timestamp'] = pd.to_datetime(merged['timestamp'])
        merged.set_index('timestamp', inplace=True)
        merged.sort_index(inplace=True)
        
        # Rolling correlation
        merged['correlation'] = merged['price1'].rolling(f'{window}S').corr(merged['price2'])
        
        merged.reset_index(inplace=True)
        return merged[['timestamp', 'correlation', 'price1', 'price2']]
    
    def compute(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Compute correlation (alias for compute_pair)."""
        return self.compute_pair(data, symbol1, symbol2, **kwargs)

