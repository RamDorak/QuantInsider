"""Augmented Dickey-Fuller test for stationarity."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase
from statsmodels.tsa.stattools import adfuller

class ADFTest(AnalyticsBase):
    """Augmented Dickey-Fuller test for stationarity."""
    
    def __init__(self):
        super().__init__("ADF Test")
    
    def compute(
        self,
        data: pd.DataFrame,
        maxlag: int = None,
        regression: str = "c",
        **kwargs
    ) -> Dict[str, Any]:
        """Perform ADF test for stationarity.
        
        Args:
            data: DataFrame with timestamp and value columns
            maxlag: Maximum lag order (None for automatic)
            regression: Type of regression ("c" for constant, "ct" for constant+trend, "nc" for none)
            
        Returns:
            Dictionary with ADF test results: adf_stat, pvalue, critical_values, etc.
        """
        if 'value' not in data.columns and 'price' in data.columns:
            data = data.copy()
            data['value'] = data['price']
        
        self.validate_data(data, ['timestamp', 'value'])
        
        df = data.copy()
        df = df.sort_values('timestamp')
        values = df['value'].values
        
        if len(values) < 10:
            raise ValueError("Insufficient data for ADF test (need at least 10 observations)")
        
        # Remove NaN values
        values = values[~np.isnan(values)]
        
        if len(values) < 10:
            raise ValueError("Insufficient valid data for ADF test")
        
        # Perform ADF test
        result = adfuller(values, maxlag=maxlag, regression=regression, autolag='AIC')
        
        adf_stat, pvalue, usedlag, nobs, critical_values, icbest = result
        
        return {
            'adf_statistic': float(adf_stat),
            'pvalue': float(pvalue),
            'usedlag': int(usedlag),
            'nobs': int(nobs),
            'critical_values': {k: float(v) for k, v in critical_values.items()},
            'icbest': float(icbest) if icbest else None,
            'is_stationary': pvalue < 0.05,  # Common threshold
            'regression': regression,
        }

