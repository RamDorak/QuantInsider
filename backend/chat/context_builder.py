"""Build context from current analytics data for the chatbot."""
import pandas as pd
import time
from typing import Dict, Any, Optional
from backend.data.storage import TickStorage
from backend.analytics.spread import SpreadAnalytics
from backend.analytics.zscore import ZScoreAnalytics
from backend.analytics.correlation import CorrelationAnalytics
from backend.analytics.price_stats import PriceStats
from backend.utils.logger import logger

class ContextBuilder:
    """Builds context string from current market data and analytics."""
    
    def __init__(self, storage: Optional[TickStorage] = None):
        """Initialize context builder.
        
        Args:
            storage: TickStorage instance (creates new if None)
        """
        self.storage = storage or TickStorage()
        self.spread_analytics = SpreadAnalytics()
        self.zscore_analytics = ZScoreAnalytics()
        self.correlation_analytics = CorrelationAnalytics()
        self.price_stats = PriceStats()
    
    def build(self, symbols: Optional[list] = None, time_window_hours: int = 1) -> str:
        """Build context string from current analytics.
        
        Args:
            symbols: List of symbols to include (uses all available if None)
            time_window_hours: Hours of historical data to include
            
        Returns:
            Formatted context string
        """
        try:
            available_symbols = self.storage.get_symbols()
            if not available_symbols:
                return "No market data available. Please wait for data ingestion to start."
            
            if symbols is None:
                symbols = available_symbols[:5]  # Limit to first 5 symbols
            
            end_time = time.time()
            start_time = end_time - (time_window_hours * 3600)
            
            context_parts = []
            
            # Price data summary - simplified format with symbol aliases
            context_parts.append("Current Prices (last hour):")
            for symbol in symbols:
                ticks = self.storage.get_ticks(symbol=symbol, start_time=start_time, limit=100)
                if not ticks.empty:
                    latest_price = ticks.iloc[0]['price']
                    oldest_price = ticks.iloc[-1]['price']
                    price_change = ((latest_price - oldest_price) / oldest_price) * 100 if oldest_price > 0 else 0
                    # Add symbol alias for better recognition (ETHUSDT -> ETH/USDT)
                    symbol_display = symbol.upper().replace('USDT', '')
                    context_parts.append(f"{symbol_display} ({symbol.upper()}): ${latest_price:,.2f} ({price_change:+.2f}% change)")
            
            # Spread analysis - simplified
            if len(symbols) >= 2:
                context_parts.append("\nSpread Analysis:")
                for i in range(min(3, len(symbols))):
                    for j in range(i+1, min(i+2, len(symbols))):
                        sym1, sym2 = symbols[i], symbols[j]
                        try:
                            ticks1 = self.storage.get_ticks(symbol=sym1, start_time=start_time, limit=500)
                            ticks2 = self.storage.get_ticks(symbol=sym2, start_time=start_time, limit=500)
                            
                            if not ticks1.empty and not ticks2.empty:
                                all_ticks = pd.concat([ticks1, ticks2]).sort_values('timestamp')
                                spread_stats = self.spread_analytics.compute(all_ticks, sym1, sym2, normalize=True)
                                
                                spread_mean = spread_stats.get('mean', 0)
                                spread_current = spread_stats.get('current', 0)
                                spread_std = spread_stats.get('std', 0)
                                
                                if not (pd.isna(spread_mean) or pd.isna(spread_current)):
                                    context_parts.append(
                                        f"{sym1.upper()}/{sym2.upper()}: "
                                        f"current={spread_current:.6f}, "
                                        f"mean={spread_mean:.6f}, "
                                        f"std={spread_std:.6f}"
                                    )
                                    
                                    # Add z-score for spread
                                    try:
                                        spread_ts = self.spread_analytics.compute_time_series(all_ticks, sym1, sym2, normalize=True)
                                        if not spread_ts.empty:
                                            zscore_stats = self.zscore_analytics.compute(spread_ts, lookback=100, value_col='spread')
                                            zscore_current = zscore_stats.get('current', 0)
                                            if not pd.isna(zscore_current):
                                                context_parts.append(f"  Z-score: {zscore_current:.2f}")
                                    except Exception:
                                        pass
                        except Exception as e:
                            logger.debug(f"Error computing spread for {sym1}/{sym2}: {e}")
                            continue
            
            # Correlation summary - simplified
            if len(symbols) >= 2:
                context_parts.append("\nCorrelations:")
                try:
                    all_data = []
                    for symbol in symbols[:5]:
                        ticks = self.storage.get_ticks(symbol=symbol, start_time=start_time, limit=500)
                        if not ticks.empty:
                            all_data.append(ticks)
                    
                    if all_data:
                        combined = pd.concat(all_data).sort_values('timestamp')
                        corr_matrix = self.correlation_analytics.compute_matrix(combined, symbols[:5], window=300)
                        
                        if not corr_matrix.empty:
                            for i in range(min(3, len(corr_matrix))):
                                for j in range(i+1, min(i+2, len(corr_matrix))):
                                    corr_val = corr_matrix.iloc[i, j]
                                    if not pd.isna(corr_val):
                                        context_parts.append(
                                            f"{corr_matrix.index[i].upper()}/{corr_matrix.columns[j].upper()}: {corr_val:.3f}"
                                        )
                except Exception as e:
                    logger.debug(f"Error computing correlation: {e}")
            
            # Price statistics summary - include all symbols
            context_parts.append("\nPrice Statistics (last hour):")
            for symbol in symbols:  # Include all symbols
                ticks = self.storage.get_ticks(symbol=symbol, start_time=start_time, limit=1000)
                if not ticks.empty:
                    try:
                        stats = self.price_stats.compute(ticks)
                        mean_price = stats.get('mean', 0)
                        std_price = stats.get('std', 0)
                        min_price = stats.get('min', 0)
                        max_price = stats.get('max', 0)
                        median_price = stats.get('median', 0)
                        count = stats.get('count', 0)
                        
                        if not (pd.isna(mean_price) or pd.isna(std_price)):
                            # Format symbol name to be recognizable (ETHUSDT -> ETH, BTCUSDT -> BTC)
                            symbol_display = symbol.upper().replace('USDT', '')
                            current_price = ticks.iloc[0]['price']
                            
                            # Calculate position indicators for trading insights
                            price_vs_mean_pct = ((current_price - mean_price) / mean_price * 100) if mean_price > 0 else 0
                            price_range_position = ((current_price - min_price) / (max_price - min_price) * 100) if (max_price - min_price) > 0 else 50
                            volatility_pct = (std_price / mean_price * 100) if mean_price > 0 else 0
                            
                            context_parts.append(
                                f"{symbol_display} ({symbol.upper()}): "
                                f"current=${current_price:,.2f}, "
                                f"mean=${mean_price:,.2f} ({price_vs_mean_pct:+.2f}% vs mean), "
                                f"median=${median_price:,.2f}, "
                                f"std=${std_price:,.2f} (volatility={volatility_pct:.2f}%), "
                                f"range=${min_price:,.2f}-${max_price:,.2f} (position={price_range_position:.1f}%), "
                                f"data_points={count}"
                            )
                    except Exception as e:
                        logger.debug(f"Error computing price stats for {symbol}: {e}")
                        continue
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error building context: {e}")
            return f"Error building context: {str(e)}"

