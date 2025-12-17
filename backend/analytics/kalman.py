"""Kalman filter for dynamic hedge ratio estimation."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase

class KalmanFilterHedgeRatio(AnalyticsBase):
    """Dynamic hedge ratio estimation using Kalman filter."""
    
    def __init__(self):
        super().__init__("Kalman Filter Hedge Ratio")
    
    def compute(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        initial_state: float = 1.0,
        process_noise: float = 0.01,
        measurement_noise: float = 0.1,
        **kwargs
    ) -> Dict[str, Any]:
        """Compute dynamic hedge ratio using Kalman filter.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol (independent)
            symbol2: Second symbol (dependent)
            initial_state: Initial hedge ratio estimate
            process_noise: Process noise covariance (Q)
            measurement_noise: Measurement noise covariance (R)
            
        Returns:
            Dictionary with Kalman filter results: hedge_ratios, filtered_values, etc.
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
        
        if len(merged) < 2:
            raise ValueError("Insufficient overlapping data")
        
        merged = merged.sort_values('timestamp').reset_index(drop=True)
        
        # Kalman filter parameters
        x = initial_state  # State (hedge ratio)
        P = 1.0  # State covariance
        Q = process_noise  # Process noise
        R = measurement_noise  # Measurement noise
        
        hedge_ratios = []
        filtered_values = []
        
        for i in range(len(merged)):
            price1 = merged.loc[i, 'price1']
            price2 = merged.loc[i, 'price2']
            
            # Prediction step
            x_pred = x
            P_pred = P + Q
            
            # Update step
            # Measurement: price2 = hedge_ratio * price1
            y = price2
            H = price1  # Observation matrix
            
            # Kalman gain
            K = P_pred * H / (H * P_pred * H + R)
            
            # Update state
            x = x_pred + K * (y - H * x_pred)
            P = (1 - K * H) * P_pred
            
            hedge_ratios.append(x)
            filtered_values.append(x * price1)
        
        merged['hedge_ratio'] = hedge_ratios
        merged['filtered_price2'] = filtered_values
        
        return {
            'current_hedge_ratio': float(hedge_ratios[-1]),
            'mean_hedge_ratio': float(np.mean(hedge_ratios)),
            'std_hedge_ratio': float(np.std(hedge_ratios)),
            'time_series': merged[['timestamp', 'hedge_ratio', 'price1', 'price2', 'filtered_price2']].to_dict('records'),
        }

