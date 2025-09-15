from app import db
from datetime import datetime

class FAQ(db.Model):
    __tablename__ = 'faq'
    
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.String(500), nullable=False)
    answer = db.Column(db.Text, nullable=False)
    order_index = db.Column(db.Integer, default=0)  # For ordering questions
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<FAQ {self.question[:50]}...>'
    
    @classmethod
    def get_all_active(cls):
        """Get all active FAQ items ordered by order_index"""
        return cls.query.filter_by(is_active=True).order_by(cls.order_index).all()
    
    @classmethod
    def get_by_id(cls, faq_id):
        """Get a specific FAQ item"""
        return cls.query.get(faq_id)
