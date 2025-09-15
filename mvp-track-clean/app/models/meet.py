from app import db

class Meet(db.Model):
    __tablename__ = 'meets'
    id = db.Column(db.Integer, primary_key=True)
    meet_name = db.Column(db.String(200))
    meet_code = db.Column(db.String(20))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    facility = db.Column(db.String(100))
    location = db.Column(db.String(100))
