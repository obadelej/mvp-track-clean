from app import db

class Performance(db.Model):
    __tablename__ = 'performances'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    meet_id = db.Column(db.Integer, db.ForeignKey('meets.id'))
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))
    mark = db.Column(db.Float)
    wind = db.Column(db.Float)
    date_done = db.Column(db.Date)
    
    # Relationships
    athlete = db.relationship('Athlete', backref='performances')
    event = db.relationship('Event', backref='performances')
    meet = db.relationship('Meet', backref='performances')
    team = db.relationship('Team', backref='performances')
