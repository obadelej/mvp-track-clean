from app import db

class Coach(db.Model):
    __tablename__ = 'coaches'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10))
    bio = db.Column(db.Text)
    image_link = db.Column(db.String(200))
    role = db.Column(db.String(100))
    area = db.Column(db.String(200))
