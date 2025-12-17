"""Statistics table component with export functionality."""
import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, Any, Optional
from datetime import datetime
from backend.config import EXPORT_DIR

def display_stats_table(
    stats_data: pd.DataFrame,
    title: str = "Statistics",
    export_filename: Optional[str] = None
):
    """Display statistics table with CSV export.
    
    Args:
        stats_data: DataFrame with statistics (must have timestamp column)
        title: Table title
        export_filename: Optional filename for export (without extension)
    """
    if stats_data.empty:
        st.info("No statistics data available")
        return
    
    st.subheader(title)
    
    # Display table
    st.dataframe(stats_data, use_container_width=True, height=400)
    
    # Export button
    col1, col2 = st.columns([1, 4])
    
    with col1:
        if st.button("📥 Export CSV", key=f"export_{title}"):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = export_filename or f"stats_{timestamp}"
            filepath = EXPORT_DIR / f"{filename}.csv"
            
            stats_data.to_csv(filepath, index=False)
            st.success(f"Exported to {filepath}")
            
            # Provide download link
            with open(filepath, 'rb') as f:
                st.download_button(
                    label="Download CSV",
                    data=f.read(),
                    file_name=f"{filename}.csv",
                    mime="text/csv",
                    key=f"download_{title}"
                )

def create_stats_dataframe(
    timestamps: pd.Series,
    stats_dict: Dict[str, Any],
    additional_cols: Optional[Dict[str, pd.Series]] = None
) -> pd.DataFrame:
    """Create statistics DataFrame from various sources.
    
    Args:
        timestamps: Series of timestamps
        stats_dict: Dictionary with statistic names and values (scalars or series)
        additional_cols: Optional dictionary of additional columns
        
    Returns:
        DataFrame with timestamp and statistics columns
    """
    data = {'timestamp': timestamps}
    
    # Add statistics (handle both scalars and series)
    for key, value in stats_dict.items():
        if isinstance(value, (int, float)):
            # Scalar: repeat for all timestamps
            data[key] = [value] * len(timestamps)
        elif isinstance(value, pd.Series):
            # Series: align with timestamps
            data[key] = value.values
        else:
            data[key] = [value] * len(timestamps)
    
    # Add additional columns
    if additional_cols:
        for key, value in additional_cols.items():
            if isinstance(value, pd.Series):
                data[key] = value.values
            else:
                data[key] = [value] * len(timestamps)
    
    df = pd.DataFrame(data)
    
    # Ensure timestamp is datetime
    if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
        df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    return df

def display_summary_stats(
    stats: Dict[str, Any],
    title: str = "Summary Statistics"
):
    """Display summary statistics as key-value pairs.
    
    Args:
        stats: Dictionary with statistic names and values
        title: Section title
    """
    st.subheader(title)
    
    # Filter out None, NaN, and non-numeric values for display
    display_stats = {}
    for key, value in stats.items():
        # Skip None, NaN, and boolean values (like 'normalized')
        if value is None:
            continue
        if isinstance(value, float) and (np.isnan(value) or np.isinf(value)):
            continue
        if isinstance(value, bool):
            continue  # Skip boolean flags
        display_stats[key] = value
    
    if not display_stats:
        st.info("No valid statistics available. This may indicate insufficient data or calculation errors.")
        return
    
    # Display as columns
    cols = st.columns(min(len(display_stats), 4))
    
    for idx, (key, value) in enumerate(display_stats.items()):
        with cols[idx % len(cols)]:
            if isinstance(value, float):
                st.metric(key.replace('_', ' ').title(), f"{value:,.2f}")
            elif isinstance(value, int):
                st.metric(key.replace('_', ' ').title(), f"{value:,}")
            else:
                st.metric(key.replace('_', ' ').title(), str(value))

