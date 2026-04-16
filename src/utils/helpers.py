"""Helper utilities"""
from datetime import datetime, timedelta
from typing import Optional
from dateutil import parser
import pytz


def parse_datetime(date_string: str) -> Optional[datetime]:
    """Parse datetime from string"""
    try:
        return parser.parse(date_string)
    except Exception:
        return None


def parse_relative_time(time_string: str) -> Optional[datetime]:
    """Parse relative time like '2h', '30m', '1d'"""
    time_string = time_string.lower().strip()
    
    try:
        if time_string.endswith('m'):
            minutes = int(time_string[:-1])
            return datetime.now() + timedelta(minutes=minutes)
        elif time_string.endswith('h'):
            hours = int(time_string[:-1])
            return datetime.now() + timedelta(hours=hours)
        elif time_string.endswith('d'):
            days = int(time_string[:-1])
            return datetime.now() + timedelta(days=days)
        elif time_string.endswith('w'):
            weeks = int(time_string[:-1])
            return datetime.now() + timedelta(weeks=weeks)
    except ValueError:
        pass
    
    return None


def format_datetime(dt: datetime, format_str: str = "%Y-%m-%d %H:%M") -> str:
    """Format datetime to string"""
    return dt.strftime(format_str)


def get_time_window_dates(window: str) -> tuple[datetime, datetime]:
    """Get start and end dates for time window"""
    now = datetime.now()
    
    if window == "this_week":
        start = now - timedelta(days=now.weekday())
        end = start + timedelta(days=7)
    elif window == "this_month":
        start = now.replace(day=1)
        next_month = start.replace(day=28) + timedelta(days=4)
        end = next_month - timedelta(days=next_month.day)
    elif window == "this_quarter":
        quarter = (now.month - 1) // 3
        start = now.replace(month=quarter * 3 + 1, day=1)
        end = start + timedelta(days=90)
    else:
        start = now
        end = now + timedelta(days=365)
    
    return start, end


def humanize_datetime(dt: datetime) -> str:
    """Convert datetime to human-readable format"""
    now = datetime.now()
    diff = dt - now
    
    if diff.days == 0:
        if diff.seconds < 3600:
            minutes = diff.seconds // 60
            return f"через {minutes} мин"
        else:
            hours = diff.seconds // 3600
            return f"через {hours} ч"
    elif diff.days == 1:
        return "завтра"
    elif diff.days == -1:
        return "вчера"
    elif 0 < diff.days < 7:
        return f"через {diff.days} дн"
    elif diff.days < 0 and diff.days > -7:
        return f"{abs(diff.days)} дн назад"
    else:
        return format_datetime(dt, "%d.%m.%Y")
