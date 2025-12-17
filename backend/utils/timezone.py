"""Timezone utilities for converting UTC to IST."""
from datetime import datetime, timezone, timedelta

# IST is UTC+5:30
IST_OFFSET = timedelta(hours=5, minutes=30)
IST_TIMEZONE = timezone(IST_OFFSET)

def utc_to_ist(utc_timestamp):
    """Convert UTC timestamp to IST datetime.
    
    Args:
        utc_timestamp: Unix timestamp (float) or datetime object
        
    Returns:
        datetime object in IST timezone
    """
    if isinstance(utc_timestamp, datetime):
        # If it's already a datetime, assume UTC and convert
        if utc_timestamp.tzinfo is None:
            # Naive datetime - assume UTC
            utc_dt = utc_timestamp.replace(tzinfo=timezone.utc)
        else:
            utc_dt = utc_timestamp.astimezone(timezone.utc)
    else:
        # Unix timestamp - convert to UTC datetime first
        utc_dt = datetime.fromtimestamp(utc_timestamp, tz=timezone.utc)
    
    # Convert to IST
    ist_dt = utc_dt.astimezone(IST_TIMEZONE)
    return ist_dt

def now_ist():
    """Get current time in IST.
    
    Returns:
        datetime object in IST timezone
    """
    return datetime.now(IST_TIMEZONE)

def format_ist_time(dt, format_str='%H:%M:%S'):
    """Format datetime in IST timezone.
    
    Args:
        dt: datetime object (will be converted to IST if not already)
        format_str: strftime format string
        
    Returns:
        Formatted time string in IST
    """
    if isinstance(dt, datetime):
        if dt.tzinfo is None:
            # Naive datetime - assume UTC and convert
            ist_dt = utc_to_ist(dt)
        else:
            ist_dt = dt.astimezone(IST_TIMEZONE)
    else:
        # Unix timestamp
        ist_dt = utc_to_ist(dt)
    
    return ist_dt.strftime(format_str)

