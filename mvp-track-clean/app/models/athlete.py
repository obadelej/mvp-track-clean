from app import db

class Athlete(db.Model):
    __tablename__ = 'athletes'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column('Address', db.String(200))
    gender = db.Column(db.String(1))  # M or F
    image_link = db.Column(db.String(200))  # Store uploaded image path

class AthleteEvent(db.Model):
    __tablename__ = 'athlete_events'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))

class AthleteBio(db.Model):
    __tablename__ = 'athlete_bio'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    bio = db.Column(db.Text)

class AthletePB(db.Model):
    __tablename__ = 'athlete_pbs'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    pb = db.Column(db.Float)
