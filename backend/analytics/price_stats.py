"""Price statistics analytics."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase
from backend.utils.resampling import calculate_vwap

class PriceStats(AnalyticsBase):
    """Compute price statistics."""
    
    def __init__(self):
        super().__init__("Price Statistics")
    
    def compute(
        self,
        data: pd.DataFrame,
        timeframe: str = "1m",
        **kwargs
    ) -> Dict[str, Any]:
        """Compute price statistics.
        
        Args:
            data: DataFrame with timestamp, symbol, price, quantity columns
            timeframe: Timeframe for aggregation (default: "1m")
            
        Returns:
            Dictionary with statistics: mean, std, min, max, percentiles, vwap
        """
        self.validate_data(data, ['timestamp', 'price'])
        
        prices = data['price'].values
        
        stats = {
            'mean': float(np.mean(prices)),
            'std': float(np.std(prices)),
            'min': float(np.min(prices)),
            'max': float(np.max(prices)),
            'median': float(np.median(prices)),
            'p25': float(np.percentile(prices, 25)),
            'p75': float(np.percentile(prices, 75)),
            'p95': float(np.percentile(prices, 95)),
            'p99': float(np.percentile(prices, 99)),
            'count': len(prices),
        }
        
        # Calculate VWAP if quantity is available
        if 'quantity' in data.columns:
            try:
                vwap_series = calculate_vwap(data, timeframe)
                if not vwap_series.empty:
                    stats['vwap'] = float(vwap_series.iloc[-1])
            except Exception as e:
                stats['vwap'] = None
        
        return stats
    
    def compute_rolling(
        self,
        data: pd.DataFrame,
        window: int = 60,
        **kwargs
    ) -> pd.DataFrame:
        """Compute rolling price statistics.
        
        Args:
            data: DataFrame with timestamp, price columns
            window: Rolling window size in seconds
            
        Returns:
            DataFrame with rolling statistics
        """
        self.validate_data(data, ['timestamp', 'price'])
        
        df = data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df.set_index('timestamp', inplace=True)
        df.sort_index(inplace=True)
        
        # Rolling window
        rolling = df['price'].rolling(f'{window}S')
        
        result = pd.DataFrame({
            'timestamp': df.index,
            'price': df['price'],
            'rolling_mean': rolling.mean(),
            'rolling_std': rolling.std(),
            'rolling_min': rolling.min(),
            'rolling_max': rolling.max(),
        })
        
        result.reset_index(drop=True, inplace=True)
        return result

