from datetime import datetime, timedelta
import re
from app.models.club_settings import ClubSettings

def nl2br_filter(text):
    """Template filter for converting newlines to <br> tags"""
    if text:
        return text.replace('\n', '<br>')
    return text

def is_admin_role(role):
    """Check if a role has administrative privileges"""
    admin_roles = ['admin', 'director', 'executive']
    return role in admin_roles

def is_running_event(event_code):
    """Check if an event is a running event (time-based)"""
    if not event_code:
        return False
    
    # Running events are numeric or have 'H' for hurdles
    running_events = ['80', '100', '150', '200', '400', '800', '1500', '3000', '5000', '100H', '110H', '400H']
    return event_code in running_events

def convert_seconds_to_time_format(seconds):
    """Convert seconds to mm:ss.00 format for display"""
    if seconds is None or seconds <= 0:
        return "N/A"
    
    # For running events, if greater than or equal to 60 seconds, convert to mm:ss.00 format
    if seconds >= 60:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}:{remaining_seconds:05.2f}"
    else:
        return f"{seconds:.2f}"

def convert_time_format_to_seconds(time_str):
    """Convert mm:ss.00 format to seconds for storage"""
    if not time_str or time_str.strip() == '':
        return None
    
    time_str = time_str.strip()
    
    # If it's already a number (seconds), return as float
    try:
        return float(time_str)
    except ValueError:
        pass
    
    # Check if it contains colon (mm:ss.00 format)
    if ':' in time_str:
        mark_parts = time_str.split(':')
        if len(mark_parts) > 1:
            try:
                minutes = float(mark_parts[0])
                seconds = float(mark_parts[1])
                return minutes * 60 + seconds
            except ValueError:
                return None
    
    return None

def event_sort_key(event):
    """Sort events: numbers only first, then numbers+letters, then letters only"""
    display_name = event.event_code or event.event_name or ""
    if not display_name:
        return (2, 0, display_name)  # 2 for empty names
    
    # Check if it's numbers only
    if display_name.isdigit():
        return (0, int(display_name), display_name)  # 0 for numbers only
    
    # Check if it starts with a number
    if display_name[0].isdigit():
        # Extract the number part and convert to int for numerical sorting
        number_match = re.match(r'(\d+)', display_name)
        if number_match:
            return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
    
    return (2, 0, display_name)  # 2 for letters only

def random_color(index):
    """Return a random color class for timeline markers"""
    colors = ['primary', 'success', 'warning', 'danger', 'info', 'dark', 'secondary']
    return colors[index % len(colors)]

def random_icon(index):
    """Return a random icon for timeline markers"""
    icons = ['star', 'trophy', 'medal', 'crown', 'rocket', 'eye', 'heart', 'gem']
    return icons[index % len(icons)]

def parse_date_string(date_str):
    """Convert date string to Date object with comprehensive format support"""
    try:
        if not date_str or not date_str.strip():
            return None
        
        date_str = date_str.strip()
        
        # Handle datetime strings (remove time part)
        if ' ' in date_str:
            date_str = date_str.split(' ')[0]
        
        # Try different date formats
        formats_to_try = [
            '%d/%m/%Y',    # DD/MM/YYYY
            '%d-%m-%Y',    # DD-MM-YYYY
            '%d.%m.%Y',    # DD.MM.YYYY
            '%Y-%m-%d',    # YYYY-MM-DD
            '%m/%d/%Y',    # MM/DD/YYYY
            '%d/%m/%y',    # DD/MM/YY
            '%d-%m-%y',    # DD-MM-YY
            '%Y/%m/%d',    # YYYY/MM/DD
            '%d.%m.%y',    # DD.MM.YY
        ]
        
        for fmt in formats_to_try:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        # Handle special cases
        # 1. Handle "15 – 17.8.2025" (en dash)
        if '–' in date_str:
            parts = date_str.split('–')
            if len(parts) == 2:
                date_part = parts[1].strip()
                for fmt in formats_to_try:
                    try:
                        return datetime.strptime(date_part, fmt).date()
                    except ValueError:
                        continue
        
        # 2. Handle "28.07 – 02.08.2026" (en dash with full dates)
        if '–' in date_str and '.' in date_str:
            parts = date_str.split('–')
            if len(parts) == 2:
                # Try the second part (end date)
                end_part = parts[1].strip()
                for fmt in formats_to_try:
                    try:
                        return datetime.strptime(end_part, fmt).date()
                    except ValueError:
                        continue
        
        # 3. Handle "13 – 22.9.2025" (en dash with partial start)
        if '–' in date_str and len(date_str.split('–')) == 2:
            parts = date_str.split('–')
            start_part = parts[0].strip()
            end_part = parts[1].strip()
            
            # Try to parse end part first
            for fmt in formats_to_try:
                try:
                    end_date = datetime.strptime(end_part, fmt).date()
                    # If start part is just a day number, construct full date
                    if start_part.isdigit() and len(start_part) <= 2:
                        try:
                            day = int(start_part)
                            if 1 <= day <= 31:
                                return end_date.replace(day=day)
                        except:
                            pass
                    return end_date
                except ValueError:
                    continue
        
        return None
    except Exception as e:
        print(f"Error parsing date '{date_str}': {e}")
        return None

def get_club_logo():
    """Get the current club logo path"""
    try:
        from app.services.photo_service import get_club_logo_path
        return get_club_logo_path()
    except Exception as e:
        print(f"Error getting club logo: {e}")
        return 'img/logos/mvp_logo2.png'
