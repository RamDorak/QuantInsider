"""Alert evaluation engine."""
import json
import threading
from typing import Dict, List, Optional, Callable
from datetime import datetime
from pathlib import Path
from backend.config import EXPORT_DIR
from backend.utils.logger import logger

class Alert:
    """Represents a single alert rule."""
    
    def __init__(
        self,
        name: str,
        condition_type: str,
        threshold: float,
        symbol: Optional[str] = None,
        symbol2: Optional[str] = None,
        enabled: bool = True
    ):
        """Initialize alert.
        
        Args:
            name: Alert name/identifier
            condition_type: Type of condition ("zscore", "spread", "correlation")
            threshold: Threshold value
            symbol: Primary symbol (required)
            symbol2: Secondary symbol (for pair-based alerts)
            enabled: Whether alert is enabled
        """
        self.name = name
        self.condition_type = condition_type
        self.threshold = threshold
        self.symbol = symbol.lower() if symbol else None
        self.symbol2 = symbol2.lower() if symbol2 else None
        self.enabled = enabled
        self.created_at = datetime.now()
        self.last_triggered = None
        self.trigger_count = 0
    
    def to_dict(self) -> dict:
        """Convert alert to dictionary."""
        return {
            'name': self.name,
            'condition_type': self.condition_type,
            'threshold': self.threshold,
            'symbol': self.symbol,
            'symbol2': self.symbol2,
            'enabled': self.enabled,
            'created_at': self.created_at.isoformat(),
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'trigger_count': self.trigger_count,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Alert':
        """Create alert from dictionary."""
        alert = cls(
            name=data['name'],
            condition_type=data['condition_type'],
            threshold=data['threshold'],
            symbol=data.get('symbol'),
            symbol2=data.get('symbol2'),
            enabled=data.get('enabled', True)
        )
        if 'last_triggered' in data and data['last_triggered']:
            alert.last_triggered = datetime.fromisoformat(data['last_triggered'])
        alert.trigger_count = data.get('trigger_count', 0)
        return alert
    
    def check_condition(self, value: float, comparison: str = ">") -> bool:
        """Check if condition is met.
        
        Args:
            value: Current value to check
            comparison: Comparison operator (">", "<", ">=", "<=")
            
        Returns:
            True if condition is met
        """
        if not self.enabled:
            return False
        
        if comparison == ">":
            return value > self.threshold
        elif comparison == "<":
            return value < self.threshold
        elif comparison == ">=":
            return value >= self.threshold
        elif comparison == "<=":
            return value <= self.threshold
        else:
            return False

class AlertEngine:
    """Engine for evaluating and managing alerts."""
    
    def __init__(self, storage_path: Optional[Path] = None):
        """Initialize alert engine.
        
        Args:
            storage_path: Path to JSON file for alert persistence
        """
        self.storage_path = storage_path or EXPORT_DIR / "alerts.json"
        self.alerts: Dict[str, Alert] = {}
        self.lock = threading.Lock()
        self.on_trigger_callbacks: List[Callable[[Alert, dict], None]] = []
        self.load_alerts()
    
    def add_alert(self, alert: Alert) -> bool:
        """Add an alert.
        
        Args:
            alert: Alert instance
            
        Returns:
            True if added successfully
        """
        with self.lock:
            if alert.name in self.alerts:
                logger.warning(f"Alert '{alert.name}' already exists")
                return False
            
            self.alerts[alert.name] = alert
            self.save_alerts()
            logger.info(f"Added alert: {alert.name}")
            return True
    
    def remove_alert(self, name: str) -> bool:
        """Remove an alert.
        
        Args:
            name: Alert name
            
        Returns:
            True if removed successfully
        """
        with self.lock:
            if name not in self.alerts:
                return False
            
            del self.alerts[name]
            self.save_alerts()
            logger.info(f"Removed alert: {name}")
            return True
    
    def update_alert(self, name: str, **kwargs) -> bool:
        """Update alert properties.
        
        Args:
            name: Alert name
            **kwargs: Properties to update
            
        Returns:
            True if updated successfully
        """
        with self.lock:
            if name not in self.alerts:
                return False
            
            alert = self.alerts[name]
            for key, value in kwargs.items():
                if hasattr(alert, key):
                    setattr(alert, key, value)
            
            self.save_alerts()
            return True
    
    def get_alert(self, name: str) -> Optional[Alert]:
        """Get alert by name."""
        return self.alerts.get(name)
    
    def get_all_alerts(self) -> List[Alert]:
        """Get all alerts."""
        return list(self.alerts.values())
    
    def evaluate_zscore(self, symbol: str, zscore: float) -> List[Alert]:
        """Evaluate z-score alerts.
        
        Args:
            symbol: Symbol to check
            zscore: Current z-score value
            
        Returns:
            List of triggered alerts
        """
        triggered = []
        
        with self.lock:
            for alert in self.alerts.values():
                if alert.condition_type == "zscore" and alert.symbol == symbol.lower():
                    if alert.check_condition(abs(zscore), ">"):
                        alert.last_triggered = datetime.now()
                        alert.trigger_count += 1
                        triggered.append(alert)
                        self._trigger_alert(alert, {'zscore': zscore, 'symbol': symbol})
        
        if triggered:
            self.save_alerts()
        
        return triggered
    
    def evaluate_spread(self, symbol1: str, symbol2: str, spread: float) -> List[Alert]:
        """Evaluate spread alerts.
        
        Args:
            symbol1: First symbol
            symbol2: Second symbol
            spread: Current spread value
            
        Returns:
            List of triggered alerts
        """
        triggered = []
        
        with self.lock:
            for alert in self.alerts.values():
                if (alert.condition_type == "spread" and 
                    alert.symbol == symbol1.lower() and 
                    alert.symbol2 == symbol2.lower()):
                    if alert.check_condition(abs(spread), ">"):
                        alert.last_triggered = datetime.now()
                        alert.trigger_count += 1
                        triggered.append(alert)
                        self._trigger_alert(alert, {
                            'spread': spread,
                            'symbol1': symbol1,
                            'symbol2': symbol2
                        })
        
        if triggered:
            self.save_alerts()
        
        return triggered
    
    def evaluate_correlation(self, symbol1: str, symbol2: str, correlation: float) -> List[Alert]:
        """Evaluate correlation alerts.
        
        Args:
            symbol1: First symbol
            symbol2: Second symbol
            correlation: Current correlation value
            
        Returns:
            List of triggered alerts
        """
        triggered = []
        
        with self.lock:
            for alert in self.alerts.values():
                if (alert.condition_type == "correlation" and 
                    alert.symbol == symbol1.lower() and 
                    alert.symbol2 == symbol2.lower()):
                    # For correlation, typically alert when it drops below threshold
                    if alert.check_condition(correlation, "<"):
                        alert.last_triggered = datetime.now()
                        alert.trigger_count += 1
                        triggered.append(alert)
                        self._trigger_alert(alert, {
                            'correlation': correlation,
                            'symbol1': symbol1,
                            'symbol2': symbol2
                        })
        
        if triggered:
            self.save_alerts()
        
        return triggered
    
    def register_callback(self, callback: Callable[[Alert, dict], None]):
        """Register callback for alert triggers.
        
        Args:
            callback: Function called when alert triggers (alert, context)
        """
        self.on_trigger_callbacks.append(callback)
    
    def _trigger_alert(self, alert: Alert, context: dict):
        """Internal method to trigger alert callbacks."""
        for callback in self.on_trigger_callbacks:
            try:
                callback(alert, context)
            except Exception as e:
                logger.error(f"Error in alert callback: {e}")
    
    def save_alerts(self):
        """Save alerts to JSON file."""
        try:
            alerts_data = [alert.to_dict() for alert in self.alerts.values()]
            with open(self.storage_path, 'w') as f:
                json.dump(alerts_data, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving alerts: {e}")
    
    def load_alerts(self):
        """Load alerts from JSON file."""
        try:
            if self.storage_path.exists():
                with open(self.storage_path, 'r') as f:
                    alerts_data = json.load(f)
                    self.alerts = {
                        alert['name']: Alert.from_dict(alert)
                        for alert in alerts_data
                    }
                logger.info(f"Loaded {len(self.alerts)} alerts")
        except Exception as e:
            logger.error(f"Error loading alerts: {e}")

