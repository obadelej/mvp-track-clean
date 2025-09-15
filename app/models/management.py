from app import db
from datetime import datetime, timezone

class Management(db.Model):
    __tablename__ = 'management'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # director, executive
    position = db.Column(db.String(100), nullable=False)  # e.g., "Club President", "Vice President"
    bio = db.Column(db.Text)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    image_link = db.Column(db.String(200))
    joined_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
