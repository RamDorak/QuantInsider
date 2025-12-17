"""Mean-reversion backtest analytics."""
import pandas as pd
import numpy as np
from typing import Dict, Any
from backend.analytics.base import AnalyticsBase
from backend.analytics.zscore import ZScoreAnalytics

class MeanReversionBacktest(AnalyticsBase):
    """Simple mean-reversion strategy backtest."""
    
    def __init__(self):
        super().__init__("Mean-Reversion Backtest")
        self.zscore_analytics = ZScoreAnalytics()
    
    def compute(
        self,
        data: pd.DataFrame,
        entry_threshold: float = 2.0,
        exit_threshold: float = 0.0,
        lookback: int = 100,
        **kwargs
    ) -> Dict[str, Any]:
        """Backtest mean-reversion strategy: enter when z-score > threshold, exit when z-score < threshold.
        
        Args:
            data: DataFrame with timestamp and value columns (e.g., spread)
            entry_threshold: Z-score threshold for entry (default: 2.0)
            exit_threshold: Z-score threshold for exit (default: 0.0)
            lookback: Lookback window for z-score calculation
            
        Returns:
            Dictionary with backtest results: trades, pnl, sharpe ratio, etc.
        """
        if 'value' not in data.columns and 'price' in data.columns:
            data = data.copy()
            data['value'] = data['price']
        
        self.validate_data(data, ['timestamp', 'value'])
        
        # Compute z-scores
        zscore_df = self.zscore_analytics.compute_time_series(data, lookback=lookback, value_col='value')
        
        if zscore_df.empty:
            raise ValueError("Insufficient data for backtest")
        
        # Strategy logic
        positions = []  # 1 = long, -1 = short, 0 = flat
        trades = []
        current_position = 0
        entry_price = None
        entry_time = None
        
        for i, row in zscore_df.iterrows():
            zscore = row['zscore']
            price = row['value']
            timestamp = row['timestamp']
            
            if current_position == 0:
                # Look for entry signal
                if zscore > entry_threshold:
                    # Enter short (expecting mean reversion down)
                    current_position = -1
                    entry_price = price
                    entry_time = timestamp
                elif zscore < -entry_threshold:
                    # Enter long (expecting mean reversion up)
                    current_position = 1
                    entry_price = price
                    entry_time = timestamp
            else:
                # Look for exit signal
                if current_position == -1 and zscore < exit_threshold:
                    # Exit short
                    pnl = entry_price - price
                    trades.append({
                        'entry_time': entry_time,
                        'exit_time': timestamp,
                        'entry_price': entry_price,
                        'exit_price': price,
                        'position': 'short',
                        'pnl': pnl,
                        'return': pnl / entry_price,
                    })
                    current_position = 0
                    entry_price = None
                    entry_time = None
                elif current_position == 1 and zscore > -exit_threshold:
                    # Exit long
                    pnl = price - entry_price
                    trades.append({
                        'entry_time': entry_time,
                        'exit_time': timestamp,
                        'entry_price': entry_price,
                        'exit_price': price,
                        'position': 'long',
                        'pnl': pnl,
                        'return': pnl / entry_price,
                    })
                    current_position = 0
                    entry_price = None
                    entry_time = None
            
            positions.append(current_position)
        
        # Close any open position at the end
        if current_position != 0:
            final_price = zscore_df.iloc[-1]['value']
            final_time = zscore_df.iloc[-1]['timestamp']
            pnl = (final_price - entry_price) * current_position
            trades.append({
                'entry_time': entry_time,
                'exit_time': final_time,
                'entry_price': entry_price,
                'exit_price': final_price,
                'position': 'long' if current_position == 1 else 'short',
                'pnl': pnl,
                'return': pnl / entry_price,
            })
        
        # Calculate performance metrics
        if not trades:
            return {
                'num_trades': 0,
                'total_pnl': 0.0,
                'win_rate': 0.0,
                'avg_return': 0.0,
                'sharpe_ratio': 0.0,
                'trades': [],
            }
        
        trades_df = pd.DataFrame(trades)
        returns = trades_df['return'].values
        
        total_pnl = trades_df['pnl'].sum()
        num_trades = len(trades)
        num_wins = (trades_df['pnl'] > 0).sum()
        win_rate = num_wins / num_trades if num_trades > 0 else 0.0
        avg_return = returns.mean()
        
        # Sharpe ratio (annualized, assuming daily returns)
        if len(returns) > 1 and returns.std() > 0:
            sharpe_ratio = np.sqrt(252) * avg_return / returns.std()
        else:
            sharpe_ratio = 0.0
        
        return {
            'num_trades': num_trades,
            'total_pnl': float(total_pnl),
            'win_rate': float(win_rate),
            'avg_return': float(avg_return),
            'sharpe_ratio': float(sharpe_ratio),
            'max_drawdown': float(trades_df['pnl'].cumsum().min()) if not trades_df.empty else 0.0,
            'trades': trades_df.to_dict('records'),
        }

