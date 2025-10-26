"""
Date utilities for calculating days ago and parsing various date formats
"""
import re
from datetime import datetime, timedelta
from typing import Optional, Union
import logging

logger = logging.getLogger(__name__)


def calculate_days_ago(date_input: Union[str, datetime]) -> int:
    """
    Calculate days ago from a date string or datetime object
    
    Args:
        date_input: Date string or datetime object
        
    Returns:
        Number of days ago (0 if today, positive if in the past)
    """
    try:
        if isinstance(date_input, datetime):
            target_date = date_input
        else:
            target_date = parse_flexible_date(str(date_input))
        
        if target_date is None:
            return 0
        
        now = datetime.now()
        delta = now - target_date
        return max(0, delta.days)
        
    except Exception as e:
        logger.error(f"Error calculating days ago: {e}")
        return 0


def parse_flexible_date(date_str: str) -> Optional[datetime]:
    """
    Parse various date formats commonly found on job boards
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        Parsed datetime object or None if parsing fails
    """
    if not date_str or not isinstance(date_str, str):
        return None
    
    date_str = date_str.strip()
    
    # Common date formats to try
    date_formats = [
        "%Y-%m-%d",           # 2024-01-15
        "%Y-%m-%dT%H:%M:%S",  # 2024-01-15T10:30:00
        "%Y-%m-%dT%H:%M:%SZ", # 2024-01-15T10:30:00Z
        "%m/%d/%Y",           # 01/15/2024
        "%d/%m/%Y",           # 15/01/2024
        "%B %d, %Y",          # January 15, 2024
        "%b %d, %Y",          # Jan 15, 2024
        "%d %B %Y",           # 15 January 2024
        "%d %b %Y",           # 15 Jan 2024
    ]
    
    # Try standard formats first
    for fmt in date_formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    # Try parsing relative dates like "2 days ago", "1 week ago"
    relative_date = parse_relative_date(date_str)
    if relative_date:
        return relative_date
    
    # Try parsing ISO format with timezone
    try:
        # Remove timezone info and parse
        clean_date = re.sub(r'[+-]\d{2}:\d{2}$', '', date_str)
        clean_date = re.sub(r'Z$', '', clean_date)
        return datetime.fromisoformat(clean_date)
    except ValueError:
        pass
    
    logger.warning(f"Could not parse date: {date_str}")
    return None


def parse_relative_date(date_str: str) -> Optional[datetime]:
    """
    Parse relative date strings like "2 days ago", "1 week ago"
    
    Args:
        date_str: Relative date string
        
    Returns:
        Calculated datetime object or None
    """
    date_str = date_str.lower().strip()
    now = datetime.now()
    
    # Patterns for relative dates
    patterns = [
        (r'(\d+)\s*days?\s*ago', lambda m: now - timedelta(days=int(m.group(1)))),
        (r'(\d+)\s*weeks?\s*ago', lambda m: now - timedelta(weeks=int(m.group(1)))),
        (r'(\d+)\s*months?\s*ago', lambda m: now - timedelta(days=int(m.group(1)) * 30)),
        (r'(\d+)\s*hours?\s*ago', lambda m: now - timedelta(hours=int(m.group(1)))),
        (r'(\d+)\s*minutes?\s*ago', lambda m: now - timedelta(minutes=int(m.group(1)))),
        (r'yesterday', lambda m: now - timedelta(days=1)),
        (r'today', lambda m: now),
        (r'just now', lambda m: now),
    ]
    
    for pattern, func in patterns:
        match = re.search(pattern, date_str)
        if match:
            try:
                return func(match)
            except (ValueError, AttributeError):
                continue
    
    return None


def format_days_ago(days: int) -> str:
    """
    Format days ago into a human-readable string
    
    Args:
        days: Number of days ago
        
    Returns:
        Formatted string
    """
    if days == 0:
        return "Today"
    elif days == 1:
        return "1 day ago"
    elif days < 7:
        return f"{days} days ago"
    elif days < 30:
        weeks = days // 7
        return f"{weeks} week{'s' if weeks > 1 else ''} ago"
    elif days < 365:
        months = days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    else:
        years = days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
