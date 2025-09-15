from app import db
from datetime import datetime, timezone

class Calendar(db.Model):
    __tablename__ = 'calendar'
    id = db.Column(db.Integer, primary_key=True)
    start_date = db.Column(db.Date)        # Start date as proper DATE type
    end_date = db.Column(db.Date)          # End date as proper DATE type
    activity = db.Column(db.String(200))   # Activity description
    venue = db.Column(db.String(200))      # Venue name
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
