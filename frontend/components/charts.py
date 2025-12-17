"""Chart components using Plotly."""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from typing import Optional, List

def plot_price_chart(
    data: pd.DataFrame,
    symbol: str,
    timeframe: str = "1m",
    title: Optional[str] = None
) -> go.Figure:
    """Create price line chart.
    
    Args:
        data: DataFrame with timestamp and price columns
        symbol: Symbol name
        timeframe: Timeframe label
        title: Chart title
        
    Returns:
        Plotly figure
    """
    if data.empty:
        return go.Figure()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=data['timestamp'],
        y=data['price'],
        mode='lines',
        name=symbol.upper(),
        line=dict(color='#1f77b4', width=2),
        hovertemplate='<b>%{fullData.name}</b><br>' +
                      'Time: %{x}<br>' +
                      'Price: $%{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=title or f"{symbol.upper()} Price ({timeframe})",
        xaxis_title="Time",
        yaxis_title="Price (USDT)",
        hovermode='x unified',
        template='plotly_white',
        height=400,
        showlegend=True,
    )
    
    return fig

def plot_candlestick(
    ohlcv: pd.DataFrame,
    symbol: str,
    title: Optional[str] = None
) -> go.Figure:
    """Create candlestick chart.
    
    Args:
        ohlcv: DataFrame with timestamp, open, high, low, close columns
        symbol: Symbol name
        title: Chart title
        
    Returns:
        Plotly figure
    """
    if ohlcv.empty:
        return go.Figure()
    
    fig = go.Figure(data=go.Candlestick(
        x=ohlcv['timestamp'],
        open=ohlcv['open'],
        high=ohlcv['high'],
        low=ohlcv['low'],
        close=ohlcv['close'],
        name=symbol.upper()
    ))
    
    fig.update_layout(
        title=title or f"{symbol.upper()} Candlestick Chart",
        xaxis_title="Time",
        yaxis_title="Price (USDT)",
        template='plotly_white',
        height=400,
        xaxis_rangeslider_visible=False,
    )
    
    return fig

def plot_spread_zscore(
    spread_data: pd.DataFrame,
    zscore_data: pd.DataFrame,
    symbol1: str,
    symbol2: str,
    title: Optional[str] = None
) -> go.Figure:
    """Create dual-axis chart for spread and z-score.
    
    Args:
        spread_data: DataFrame with timestamp and spread columns
        zscore_data: DataFrame with timestamp and zscore columns
        symbol1: First symbol
        symbol2: Second symbol
        title: Chart title
        
    Returns:
        Plotly figure with secondary y-axis
    """
    fig = go.Figure()
    
    # Spread on primary y-axis
    if not spread_data.empty:
        fig.add_trace(go.Scatter(
            x=spread_data['timestamp'],
            y=spread_data['spread'],
            mode='lines',
            name='Spread',
            line=dict(color='#1f77b4', width=2),
            yaxis='y',
            hovertemplate='Spread: %{y:.4f}<extra></extra>'
        ))
    
    # Z-score on secondary y-axis
    if not zscore_data.empty:
        fig.add_trace(go.Scatter(
            x=zscore_data['timestamp'],
            y=zscore_data['zscore'],
            mode='lines',
            name='Z-Score',
            line=dict(color='#ff7f0e', width=2),
            yaxis='y2',
            hovertemplate='Z-Score: %{y:.2f}<extra></extra>'
        ))
        
        # Add threshold lines
        fig.add_hline(y=2.0, line_dash="dash", line_color="red", 
                     annotation_text="+2σ", yref="y2")
        fig.add_hline(y=-2.0, line_dash="dash", line_color="red",
                     annotation_text="-2σ", yref="y2")
        fig.add_hline(y=0, line_dash="dot", line_color="gray", yref="y2")
    
    fig.update_layout(
        title=title or f"Spread & Z-Score: {symbol1.upper()} vs {symbol2.upper()}",
        xaxis_title="Time",
        yaxis=dict(title="Spread", side="left"),
        yaxis2=dict(title="Z-Score", side="right", overlaying="y"),
        hovermode='x unified',
        template='plotly_white',
        height=400,
        showlegend=True,
    )
    
    return fig

def plot_correlation_heatmap(
    corr_matrix: pd.DataFrame,
    title: Optional[str] = None
) -> go.Figure:
    """Create correlation heatmap.
    
    Args:
        corr_matrix: Correlation matrix DataFrame
        title: Chart title
        
    Returns:
        Plotly figure
    """
    if corr_matrix.empty:
        return go.Figure()
    
    fig = go.Figure(data=go.Heatmap(
        z=corr_matrix.values,
        x=corr_matrix.columns,
        y=corr_matrix.index,
        colorscale='RdBu',
        zmid=0,
        text=corr_matrix.values,
        texttemplate='%{text:.2f}',
        textfont={"size": 10},
        colorbar=dict(title="Correlation")
    ))
    
    fig.update_layout(
        title=title or "Correlation Matrix",
        xaxis_title="Symbol",
        yaxis_title="Symbol",
        template='plotly_white',
        height=500,
        width=600,
    )
    
    return fig

def plot_regression(
    x: pd.Series,
    y: pd.Series,
    beta: float,
    alpha: float,
    symbol1: str,
    symbol2: str,
    title: Optional[str] = None
) -> go.Figure:
    """Create regression scatter plot with fitted line.
    
    Args:
        x: Independent variable (price of symbol1)
        y: Dependent variable (price of symbol2)
        beta: Regression slope (hedge ratio)
        alpha: Regression intercept
        symbol1: First symbol name
        symbol2: Second symbol name
        title: Chart title
        
    Returns:
        Plotly figure
    """
    fig = go.Figure()
    
    # Scatter plot
    symbol1_upper = symbol1.upper()
    symbol2_upper = symbol2.upper()
    fig.add_trace(go.Scatter(
        x=x,
        y=y,
        mode='markers',
        name='Data Points',
        marker=dict(color='#1f77b4', size=4, opacity=0.6),
        hovertemplate=f'{symbol1_upper}: %{{x:,.2f}}<br>' +
                      f'{symbol2_upper}: %{{y:,.2f}}<extra></extra>'
    ))
    
    # Regression line
    x_line = pd.Series([x.min(), x.max()])
    y_line = alpha + beta * x_line
    
    fig.add_trace(go.Scatter(
        x=x_line,
        y=y_line,
        mode='lines',
        name=f'Regression (β={beta:.4f})',
        line=dict(color='red', width=2, dash='dash'),
        hovertemplate='Fitted Line<extra></extra>'
    ))
    
    fig.update_layout(
        title=title or f"Regression: {symbol2.upper()} vs {symbol1.upper()}",
        xaxis_title=f"{symbol1.upper()} Price",
        yaxis_title=f"{symbol2.upper()} Price",
        template='plotly_white',
        height=400,
        showlegend=True,
    )
    
    return fig

def plot_volume(
    data: pd.DataFrame,
    symbol: str,
    title: Optional[str] = None
) -> go.Figure:
    """Create volume bar chart.
    
    Args:
        data: DataFrame with timestamp and volume columns
        symbol: Symbol name
        title: Chart title
        
    Returns:
        Plotly figure
    """
    if data.empty:
        return go.Figure()
    
    fig = go.Figure()
    
    fig.add_trace(go.Bar(
        x=data['timestamp'],
        y=data['volume'],
        name='Volume',
        marker_color='#2ca02c',
        hovertemplate='Volume: %{y:,.2f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=title or f"{symbol.upper()} Volume",
        xaxis_title="Time",
        yaxis_title="Volume",
        template='plotly_white',
        height=300,
        showlegend=False,
    )
    
    return fig

def plot_kalman_hedge_ratio(
    data: pd.DataFrame,
    symbol1: str,
    symbol2: str,
    title: Optional[str] = None
) -> go.Figure:
    """Create Kalman filter hedge ratio time series.
    
    Args:
        data: DataFrame with timestamp and hedge_ratio columns
        symbol1: First symbol
        symbol2: Second symbol
        title: Chart title
        
    Returns:
        Plotly figure
    """
    if data.empty or 'hedge_ratio' not in data.columns:
        return go.Figure()
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=data['timestamp'],
        y=data['hedge_ratio'],
        mode='lines',
        name='Hedge Ratio',
        line=dict(color='#9467bd', width=2),
        hovertemplate='Hedge Ratio: %{y:.4f}<extra></extra>'
    ))
    
    fig.update_layout(
        title=title or f"Dynamic Hedge Ratio: {symbol1.upper()} vs {symbol2.upper()}",
        xaxis_title="Time",
        yaxis_title="Hedge Ratio (β)",
        template='plotly_white',
        height=400,
        showlegend=True,
    )
    
    return fig

