from django import template
from django.utils import timezone
from accounts.models import UserSettings

register = template.Library()

@register.filter(name='user_date')
def user_date(value, user):
    """
    Format a datetime/date object according to the user's settings.
    Usage: {{ my_date|user_date:request.user }}
    """
    if not value:
        return ""
    
    try:
        user_settings = getattr(user, 'usersettings', None)
        if not user_settings:
            date_format = 'DD/MM/YYYY'
            time_format = '12h'
        else:
            date_format = user_settings.date_format
            time_format = user_settings.time_format
    except Exception:
        date_format = 'DD/MM/YYYY'
        time_format = '12h'
        
    # Map from custom formats to Python strftime formats
    format_map = {
        'DD/MM/YYYY': '%d/%m/%Y',
        'MM/DD/YYYY': '%m/%d/%Y',
        'YYYY-MM-DD': '%Y-%m-%d',
    }
    
    time_map = {
        '12h': '%I:%M %p',
        '24h': '%H:%M',
    }
    
    # Check if value is a datetime or just a date
    has_time = hasattr(value, 'hour')
    
    fmt = format_map.get(date_format, '%d/%m/%Y')
    
    if has_time:
        fmt += " " + time_map.get(time_format, '%I:%M %p')
        
    try:
        return value.strftime(fmt)
    except Exception:
        return str(value)

@register.filter(name='get_item')
def get_item(dictionary, key):
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None
