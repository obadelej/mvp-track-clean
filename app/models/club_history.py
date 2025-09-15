from app import db
from datetime import datetime

class ClubHistory(db.Model):
    __tablename__ = 'club_history'
    
    id = db.Column(db.Integer, primary_key=True)
    section = db.Column(db.String(100), nullable=False)  # e.g., 'overview', '2020', '2021', etc.
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text)
    order_index = db.Column(db.Integer, default=0)  # For ordering sections
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<ClubHistory {self.section}: {self.title}>'
    
    @classmethod
    def get_all_active(cls):
        """Get all active history sections ordered by order_index"""
        return cls.query.filter_by(is_active=True).order_by(cls.order_index).all()
    
    @classmethod
    def get_by_section(cls, section):
        """Get a specific history section"""
        return cls.query.filter_by(section=section, is_active=True).first()
    
    @classmethod
    def get_overview(cls):
        """Get the overview section specifically"""
        return cls.get_by_section('overview')
    
    @classmethod
    def get_timeline_sections(cls):
        """Get all timeline sections (excluding overview)"""
        return cls.query.filter(
            cls.section != 'overview',
            cls.is_active == True
        ).order_by(cls.order_index).all()
