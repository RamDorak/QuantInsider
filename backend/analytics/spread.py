"""Spread analytics."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase

class SpreadAnalytics(AnalyticsBase):
    """Compute spread between trading pairs."""
    
    def __init__(self):
        super().__init__("Spread Analytics")
    
    def compute(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        normalize: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Compute spread between two symbols.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol
            symbol2: Second symbol
            normalize: If True, compute normalized spread (spread / price)
            
        Returns:
            Dictionary with spread statistics
        """
        self.validate_data(data, ['timestamp', 'symbol', 'price'])
        
        # Get data for both symbols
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
        
        if merged.empty:
            raise ValueError("No overlapping timestamps found")
        
        # Calculate spread
        merged['spread'] = merged['price1'] - merged['price2']
        
        if normalize:
            # Normalized spread: (price1 - price2) / price1
            # Avoid division by zero
            merged['spread_norm'] = merged['spread'] / merged['price1'].replace(0, np.nan)
            spread_values = merged['spread_norm'].dropna().values
        else:
            spread_values = merged['spread'].dropna().values
        
        if len(spread_values) == 0:
            raise ValueError("No valid spread values after calculation (check for NaN or zero prices)")
        
        stats = {
            'mean': float(np.mean(spread_values)),
            'std': float(np.std(spread_values)),
            'min': float(np.min(spread_values)),
            'max': float(np.max(spread_values)),
            'current': float(spread_values[-1]),
            'normalized': normalize,
        }
        
        return stats
    
    def compute_time_series(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        normalize: bool = True
    ) -> pd.DataFrame:
        """Compute spread time series.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol
            symbol2: Second symbol
            normalize: If True, compute normalized spread
            
        Returns:
            DataFrame with timestamp and spread columns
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
        
        merged['spread'] = merged['price1'] - merged['price2']
        
        if normalize:
            # Avoid division by zero
            merged['spread'] = merged['spread'] / merged['price1'].replace(0, np.nan)
            # Drop rows with NaN spread values
            merged = merged.dropna(subset=['spread'])
        
        return merged[['timestamp', 'spread', 'price1', 'price2']]

