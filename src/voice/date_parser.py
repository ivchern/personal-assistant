"""Date parser for Russian language"""
from datetime import datetime, timedelta
from typing import Optional
import re

try:
    from dateparser import parse as dateparser_parse
except ImportError:
    dateparser_parse = None


def parse_russian_date(date_string: str) -> Optional[datetime]:
    """
    Parse date in Russian language
    
    Examples:
        "завтра" → tomorrow
        "через 2 часа" → in 2 hours
        "в понедельник" → next Monday
        "17 апреля в 10 утра" → April 17 at 10 AM
    
    Args:
        date_string: Date string in Russian
    
    Returns:
        Parsed datetime or None
    """
    if not date_string:
        return None
    
    # Try dateparser first (if available)
    if dateparser_parse:
        try:
            settings = {
                'PREFER_DATES_FROM': 'future',
                'RELATIVE_BASE': datetime.now(),
                'RETURN_AS_TIMEZONE_AWARE': False
            }
            
            parsed = dateparser_parse(
                date_string,
                languages=['ru'],
                settings=settings
            )
            
            if parsed:
                return parsed
        except:
            pass
    
    # Fallback to simple parsing
    return parse_simple_date(date_string)


def parse_simple_date(date_string: str) -> Optional[datetime]:
    """Simple parser for basic Russian date expressions"""
    now = datetime.now()
    text = date_string.lower().strip()
    
    # Завтра
    if 'завтра' in text:
        base = now + timedelta(days=1)
        return extract_time(text, base)
    
    # Послезавтра
    if 'послезавтра' in text:
        base = now + timedelta(days=2)
        return extract_time(text, base)
    
    # Сегодня
    if 'сегодня' in text:
        return extract_time(text, now)
    
    # Через N часов/минут/дней/недель
    match = re.search(r'через\s+(\d+)\s+(минут|час|день|дня|дней|недел)', text)
    if match:
        num = int(match.group(1))
        unit = match.group(2)
        
        if 'минут' in unit:
            return now + timedelta(minutes=num)
        elif 'час' in unit:
            return now + timedelta(hours=num)
        elif 'день' in unit or 'дня' in unit or 'дней' in unit:
            return now + timedelta(days=num)
        elif 'недел' in unit:
            return now + timedelta(weeks=num)
    
    # Через N м/ч/д (короткая форма)
    match = re.search(r'через\s+(\d+)\s*([мчд])', text)
    if match:
        num = int(match.group(1))
        unit = match.group(2)
        
        if unit == 'м':
            return now + timedelta(minutes=num)
        elif unit == 'ч':
            return now + timedelta(hours=num)
        elif unit == 'д':
            return now + timedelta(days=num)
    
    # Дни недели
    weekdays = {
        'понедельник': 0, 'пн': 0,
        'вторник': 1, 'вт': 1,
        'среда': 2, 'ср': 2, 'среду': 2,
        'четверг': 3, 'чт': 3,
        'пятница': 4, 'пт': 4, 'пятницу': 4,
        'суббота': 5, 'сб': 5, 'субботу': 5,
        'воскресенье': 6, 'вс': 6
    }
    
    for day_name, day_num in weekdays.items():
        if day_name in text:
            days_ahead = day_num - now.weekday()
            if days_ahead <= 0:
                days_ahead += 7
            base = now + timedelta(days=days_ahead)
            return extract_time(text, base)
    
    # По умолчанию - сегодня
    return extract_time(text, now)


def extract_time(text: str, base_date: datetime) -> datetime:
    """Extract time from text"""
    # Формат "в HH:MM"
    match = re.search(r'в\s+(\d{1,2}):(\d{2})', text)
    if match:
        hour = int(match.group(1))
        minute = int(match.group(2))
        return base_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    
    # Формат "в N утра/дня/вечера/ночи"
    match = re.search(r'в\s+(\d{1,2})\s+(утра|дня|вечера|ночи)', text)
    if match:
        hour = int(match.group(1))
        period = match.group(2)
        
        if period == 'дня' and hour < 12:
            hour += 12
        elif period == 'вечера' and hour < 12:
            hour += 12
        elif period == 'ночи' and hour > 6:
            pass  # 1-6 ночи остается как есть
        
        return base_date.replace(hour=hour, minute=0, second=0, microsecond=0)
    
    # Формат "в N часов"
    match = re.search(r'в\s+(\d{1,2})\s+час', text)
    if match:
        hour = int(match.group(1))
        return base_date.replace(hour=hour, minute=0, second=0, microsecond=0)
    
    # По умолчанию - 9:00 если это будущий день, иначе текущее время
    if base_date.date() > datetime.now().date():
        return base_date.replace(hour=9, minute=0, second=0, microsecond=0)
    
    return base_date
