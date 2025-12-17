"""Regression analytics for hedge ratio calculation."""
import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, Tuple
from backend.analytics.base import AnalyticsBase
from scipy import stats
from sklearn.linear_model import HuberRegressor, TheilSenRegressor

class RegressionAnalytics(AnalyticsBase):
    """OLS and robust regression for hedge ratio estimation."""
    
    def __init__(self):
        super().__init__("Regression Analytics")
    
    def compute_ols(
        self,
        x: pd.Series,
        y: pd.Series
    ) -> Dict[str, Any]:
        """Compute OLS regression: y = alpha + beta * x.
        
        Args:
            x: Independent variable (e.g., price of asset 1)
            y: Dependent variable (e.g., price of asset 2)
            
        Returns:
            Dictionary with regression results: beta (hedge ratio), alpha, r2, pvalue, etc.
        """
        if len(x) != len(y) or len(x) < 2:
            raise ValueError("Insufficient data for regression")
        
        # Remove NaN values
        mask = ~(np.isnan(x) | np.isnan(y))
        x_clean = x[mask]
        y_clean = y[mask]
        
        if len(x_clean) < 2:
            raise ValueError("Insufficient valid data for regression")
        
        # OLS regression using scipy
        slope, intercept, r_value, p_value, std_err = stats.linregress(x_clean, y_clean)
        
        return {
            'beta': float(slope),  # Hedge ratio
            'alpha': float(intercept),
            'r2': float(r_value ** 2),
            'pvalue': float(p_value),
            'std_err': float(std_err),
            'n': len(x_clean),
            'residuals': (y_clean - (slope * x_clean + intercept)).tolist()
        }
    
    def compute_robust_huber(
        self,
        x: pd.Series,
        y: pd.Series,
        epsilon: float = 1.35
    ) -> Dict[str, Any]:
        """Compute robust regression using Huber loss.
        
        Args:
            x: Independent variable
            y: Dependent variable
            epsilon: Threshold parameter for Huber loss
            
        Returns:
            Dictionary with regression results
        """
        if len(x) != len(y) or len(x) < 2:
            raise ValueError("Insufficient data for regression")
        
        mask = ~(np.isnan(x) | np.isnan(y))
        x_clean = x[mask].values.reshape(-1, 1)
        y_clean = y[mask].values
        
        if len(x_clean) < 2:
            raise ValueError("Insufficient valid data for regression")
        
        model = HuberRegressor(epsilon=epsilon)
        model.fit(x_clean, y_clean)
        
        y_pred = model.predict(x_clean)
        r2 = 1 - np.sum((y_clean - y_pred) ** 2) / np.sum((y_clean - np.mean(y_clean)) ** 2)
        
        return {
            'beta': float(model.coef_[0]),
            'alpha': float(model.intercept_),
            'r2': float(r2),
            'n': len(x_clean),
            'method': 'huber'
        }
    
    def compute_robust_theilsen(
        self,
        x: pd.Series,
        y: pd.Series
    ) -> Dict[str, Any]:
        """Compute robust regression using Theil-Sen estimator.
        
        Args:
            x: Independent variable
            y: Dependent variable
            
        Returns:
            Dictionary with regression results
        """
        if len(x) != len(y) or len(x) < 2:
            raise ValueError("Insufficient data for regression")
        
        mask = ~(np.isnan(x) | np.isnan(y))
        x_clean = x[mask].values.reshape(-1, 1)
        y_clean = y[mask].values
        
        if len(x_clean) < 2:
            raise ValueError("Insufficient valid data for regression")
        
        model = TheilSenRegressor()
        model.fit(x_clean, y_clean)
        
        y_pred = model.predict(x_clean)
        r2 = 1 - np.sum((y_clean - y_pred) ** 2) / np.sum((y_clean - np.mean(y_clean)) ** 2)
        
        return {
            'beta': float(model.coef_[0]),
            'alpha': float(model.intercept_),
            'r2': float(r2),
            'n': len(x_clean),
            'method': 'theilsen'
        }
    
    def compute(
        self,
        data: pd.DataFrame,
        symbol1: str,
        symbol2: str,
        method: str = "ols",
        **kwargs
    ) -> Dict[str, Any]:
        """Compute hedge ratio between two symbols.
        
        Args:
            data: DataFrame with timestamp, symbol, price columns
            symbol1: First symbol (independent variable)
            symbol2: Second symbol (dependent variable)
            method: Regression method ("ols", "huber", "theilsen")
            
        Returns:
            Dictionary with regression results
        """
        self.validate_data(data, ['timestamp', 'symbol', 'price'])
        
        # Get data for both symbols
        df1 = data[data['symbol'] == symbol1.lower()].sort_values('timestamp')
        df2 = data[data['symbol'] == symbol2.lower()].sort_values('timestamp')
        
        if df1.empty or df2.empty:
            raise ValueError(f"Insufficient data for {symbol1} or {symbol2}")
        
        # Merge on timestamp (nearest match)
        merged = pd.merge_asof(
            df1[['timestamp', 'price']].rename(columns={'price': 'price1'}),
            df2[['timestamp', 'price']].rename(columns={'price': 'price2'}),
            on='timestamp',
            direction='nearest',
            tolerance=pd.Timedelta(seconds=1)
        )
        
        if len(merged) < 2:
            raise ValueError("Insufficient overlapping data for regression")
        
        x = merged['price1']
        y = merged['price2']
        
        if method == "ols":
            return self.compute_ols(x, y)
        elif method == "huber":
            return self.compute_robust_huber(x, y)
        elif method == "theilsen":
            return self.compute_robust_theilsen(x, y)
        else:
            raise ValueError(f"Unknown regression method: {method}")

