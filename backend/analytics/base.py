"""Base class for analytics modules."""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import pandas as pd

class AnalyticsBase(ABC):
    """Base class for all analytics modules."""
    
    def __init__(self, name: str):
        """Initialize analytics module.
        
        Args:
            name: Name of the analytics module
        """
        self.name = name
    
    @abstractmethod
    def compute(
        self,
        data: pd.DataFrame,
        **kwargs
    ) -> Dict[str, Any]:
        """Compute analytics on given data.
        
        Args:
            data: DataFrame with required columns (timestamp, symbol, price, etc.)
            **kwargs: Additional parameters specific to the analytics
            
        Returns:
            Dictionary with analytics results
        """
        pass
    
    def validate_data(self, data: pd.DataFrame, required_columns: list) -> bool:
        """Validate that data has required columns.
        
        Args:
            data: DataFrame to validate
            required_columns: List of required column names
            
        Returns:
            True if valid, raises ValueError otherwise
        """
        if data.empty:
            raise ValueError(f"{self.name}: Data is empty")
        
        missing = [col for col in required_columns if col not in data.columns]
        if missing:
            raise ValueError(f"{self.name}: Missing required columns: {missing}")
        
        return True
    
    def get_name(self) -> str:
        """Get analytics module name."""
        return self.name

