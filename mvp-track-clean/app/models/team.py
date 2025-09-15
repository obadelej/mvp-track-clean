from app import db

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    team_name = db.Column(db.String(100))
    team_code = db.Column(db.String(10))
    team_base = db.Column(db.String(100))
