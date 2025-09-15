from app import app, db, Athlete
from sqlalchemy import text

def add_athlete_image_column():
    with app.app_context():
        try:
            # Add the image_link column to the athletes table
            with db.engine.connect() as conn:
                conn.execute(text('ALTER TABLE athletes ADD COLUMN image_link VARCHAR(200)'))
                conn.commit()
            print("✅ Successfully added image_link column to athletes table")
            
            # Check the current athletes count
            athletes_count = Athlete.query.count()
            print(f"📊 Current athletes in database: {athletes_count}")
            
        except Exception as e:
            print(f"❌ Error adding column: {e}")
            # Check if column already exists
            try:
                with db.engine.connect() as conn:
                    result = conn.execute(text("SELECT image_link FROM athletes LIMIT 1"))
                print("✅ image_link column already exists")
            except:
                print("❌ Column does not exist and could not be created")

if __name__ == '__main__':
    add_athlete_image_column()
