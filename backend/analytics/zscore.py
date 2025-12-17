"""Z-score analytics."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase
from backend.config import ZSCORE_LOOKBACK

class ZScoreAnalytics(AnalyticsBase):
    """Compute z-score for mean reversion analysis."""
    
    def __init__(self):
        super().__init__("Z-Score Analytics")
    
    def compute(
        self,
        data: pd.DataFrame,
        lookback: int = ZSCORE_LOOKBACK,
        value_col: str = 'value',
        **kwargs
    ) -> Dict[str, Any]:
        """Compute z-score statistics.
        
        Args:
            data: DataFrame with timestamp and value columns (e.g., spread, price)
            lookback: Number of periods for rolling mean/std calculation
            value_col: Name of the value column (default: 'value')
            
        Returns:
            Dictionary with z-score statistics
        """
        # Handle column name mapping - ensure 'value' column exists
        if value_col not in data.columns:
            # Try to find a suitable column
            if 'value' in data.columns:
                # Already has 'value' column, use it
                pass
            elif 'price' in data.columns:
                data = data.copy()
                data['value'] = data['price']
            elif 'spread' in data.columns:
                data = data.copy()
                data['value'] = data['spread']
            else:
                raise ValueError(f"DataFrame must contain one of: 'value', 'price', 'spread', or '{value_col}'")
        elif value_col != 'value':
            # Rename specified column to 'value' for consistency
            data = data.copy()
            data['value'] = data[value_col]
        
        self.validate_data(data, ['timestamp', 'value'])
        
        df = data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        
        values = df['value'].values
        
        if len(values) < lookback:
            # Use all available data if insufficient
            mean = np.mean(values)
            std = np.std(values)
        else:
            # Use rolling window
            mean = np.mean(values[-lookback:])
            std = np.std(values[-lookback:])
        
        if std == 0:
            std = 1e-10  # Avoid division by zero
        
        # Current z-score
        current_zscore = (values[-1] - mean) / std
        
        # All z-scores
        zscores = (values - mean) / std
        
        stats = {
            'current': float(current_zscore),
            'mean': float(mean),
            'std': float(std),
            'min': float(np.min(zscores)),
            'max': float(np.max(zscores)),
            'lookback': lookback,
        }
        
        return stats
    
    def compute_time_series(
        self,
        data: pd.DataFrame,
        lookback: int = ZSCORE_LOOKBACK,
        value_col: str = 'value'
    ) -> pd.DataFrame:
        """Compute z-score time series.
        
        Args:
            data: DataFrame with timestamp and value columns
            lookback: Rolling window size
            value_col: Name of value column
            
        Returns:
            DataFrame with timestamp, value, zscore columns
        """
        if value_col not in data.columns and 'price' in data.columns:
            data = data.copy()
            data[value_col] = data['price']
        
        self.validate_data(data, ['timestamp', value_col])
        
        df = data.copy()
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp')
        df.reset_index(drop=True, inplace=True)
        
        values = df[value_col].values
        
        # Rolling z-score
        zscores = []
        for i in range(len(values)):
            start_idx = max(0, i - lookback + 1)
            window_values = values[start_idx:i+1]
            
            if len(window_values) < 2:
                zscores.append(0.0)
            else:
                mean = np.mean(window_values)
                std = np.std(window_values)
                if std == 0:
                    zscores.append(0.0)
                else:
                    zscores.append((values[i] - mean) / std)
        
        df['zscore'] = zscores
        
        return df[['timestamp', value_col, 'zscore']]

