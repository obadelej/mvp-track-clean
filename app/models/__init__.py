# Import all models to ensure they are registered with SQLAlchemy
from .user import User
from .athlete import Athlete, AthleteEvent, AthleteBio, AthletePB
from .event import Event
from .team import Team
from .meet import Meet
from .calendar import Calendar
from .category import Category
from .performance import Performance
from .coach import Coach
from .management import Management
from .news import News
from .club_settings import ClubSettings
from .club_history import ClubHistory
from .faq import FAQ

__all__ = [
    'User', 'Athlete', 'AthleteEvent', 'AthleteBio', 'AthletePB',
    'Event', 'Team', 'Meet', 'Calendar', 'Category', 'Performance',
    'Coach', 'Management', 'News', 'ClubSettings', 'ClubHistory', 'FAQ'
]
