from app import app, db, User
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone

def populate_management():
    with app.app_context():
        # Create sample directors
        directors_data = [
            {
                'username': 'john_smith',
                'password': 'director123',
                'role': 'director',
                'created_at': datetime(2023, 1, 15, tzinfo=timezone.utc)
            },
            {
                'username': 'sarah_johnson',
                'password': 'director123',
                'role': 'director',
                'created_at': datetime(2023, 3, 20, tzinfo=timezone.utc)
            }
        ]
        
        # Create sample executives
        executives_data = [
            {
                'username': 'mike_wilson',
                'password': 'executive123',
                'role': 'executive',
                'created_at': datetime(2023, 2, 10, tzinfo=timezone.utc)
            },
            {
                'username': 'lisa_brown',
                'password': 'executive123',
                'role': 'executive',
                'created_at': datetime(2023, 4, 5, tzinfo=timezone.utc)
            },
            {
                'username': 'david_clark',
                'password': 'executive123',
                'role': 'executive',
                'created_at': datetime(2023, 5, 12, tzinfo=timezone.utc)
            }
        ]
        
        # Add directors
        for director_data in directors_data:
            # Check if user already exists
            existing_user = User.query.filter_by(username=director_data['username']).first()
            if not existing_user:
                director = User(
                    username=director_data['username'],
                    password=generate_password_hash(director_data['password']),
                    role=director_data['role'],
                    created_at=director_data['created_at']
                )
                db.session.add(director)
                print(f"Created director: {director_data['username']}")
            else:
                print(f"Director {director_data['username']} already exists")
        
        # Add executives
        for executive_data in executives_data:
            # Check if user already exists
            existing_user = User.query.filter_by(username=executive_data['username']).first()
            if not existing_user:
                executive = User(
                    username=executive_data['username'],
                    password=generate_password_hash(executive_data['password']),
                    role=executive_data['role'],
                    created_at=executive_data['created_at']
                )
                db.session.add(executive)
                print(f"Created executive: {executive_data['username']}")
            else:
                print(f"Executive {executive_data['username']} already exists")
        
        # Commit all changes
        db.session.commit()
        print("\nManagement population completed!")
        print("\nSample login credentials:")
        print("Directors:")
        for director in directors_data:
            print(f"  Username: {director['username']}, Password: {director['password']}")
        print("Executives:")
        for executive in executives_data:
            print(f"  Username: {executive['username']}, Password: {executive['password']}")

if __name__ == '__main__':
    populate_management()
