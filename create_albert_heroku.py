#!/usr/bin/env python3
"""
Script to create Albert user on Heroku
"""

import os
import sys
from datetime import datetime, timezone

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db, User
    from werkzeug.security import generate_password_hash
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def create_albert_user():
    """Create Albert user with admin role"""
    
    with app.app_context():
        try:
            # Check if Albert already exists
            existing_user = User.query.filter_by(username='Albert').first()
            
            if existing_user:
                print("User 'Albert' already exists.")
                print("Updating role to admin...")
                existing_user.role = 'admin'
                db.session.commit()
                print("✅ User 'Albert' role updated to admin successfully!")
                return True
            else:
                # Create new Albert user
                print("Creating new admin user 'Albert'...")
                hashed_password = generate_password_hash('Albert123!')
                new_user = User(
                    username='Albert',
                    password=hashed_password,
                    role='admin',
                    created_at=datetime.now(timezone.utc)
                )
                
                db.session.add(new_user)
                db.session.commit()
                print("✅ Admin user 'Albert' created successfully!")
                return True
                
        except Exception as e:
            print(f"❌ Error creating Albert user: {e}")
            db.session.rollback()
            return False

if __name__ == "__main__":
    print("🔧 MVP Track App - Create Albert User on Heroku")
    print("=" * 50)
    
    success = create_albert_user()
    
    if success:
        print("\n🎉 Albert user setup complete!")
        print("Username: Albert")
        print("Password: Albert123!")
        print("\nYou can now log in with these credentials!")
    else:
        print("\n❌ Failed to create Albert user.")
        sys.exit(1)
