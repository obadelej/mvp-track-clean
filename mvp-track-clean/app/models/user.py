from flask_login import UserMixin
from app import db
from datetime import datetime, timezone

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, athlete, parent, supporter, director, executive
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
