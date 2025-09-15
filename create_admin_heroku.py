#!/usr/bin/env python3
"""
Non-interactive script to create an admin user for Heroku deployment
Usage: heroku run python create_admin_heroku.py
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

def create_admin_user(username="admin", password="admin123", role="admin"):
    """Create an admin user with the given credentials"""
    
    with app.app_context():
        try:
            # Check if user already exists
            existing_user = User.query.filter_by(username=username).first()
            
            if existing_user:
                print(f"User '{username}' already exists.")
                print("Updating role to admin...")
                existing_user.role = 'admin'
                db.session.commit()
                print(f"✅ User '{username}' role updated to admin successfully!")
                return True
            else:
                # Create new user
                print(f"Creating new admin user '{username}'...")
                hashed_password = generate_password_hash(password)
                new_user = User(
                    username=username,
                    password=hashed_password,
                    role=role,
                    created_at=datetime.now(timezone.utc)
                )
                
                db.session.add(new_user)
                db.session.commit()
                print(f"✅ Admin user '{username}' created successfully!")
                return True
                
        except Exception as e:
            print(f"❌ Error creating admin user: {e}")
            db.session.rollback()
            return False

def list_all_users():
    """List all users in the database"""
    with app.app_context():
        try:
            users = User.query.all()
            if not users:
                print("No users found in the database.")
                return
            
            print("\n📋 Current users in database:")
            print("-" * 50)
            for user in users:
                print(f"ID: {user.id}, Username: {user.username}, Role: {user.role}")
            print("-" * 50)
            
        except Exception as e:
            print(f"❌ Error listing users: {e}")

if __name__ == "__main__":
    print("🔧 MVP Track App - Heroku Admin User Creation")
    print("=" * 50)
    
    # List current users
    list_all_users()
    
    # Create admin user with default credentials
    success = create_admin_user("admin", "admin123", "admin")
    
    if success:
        print("\n🎉 Admin user setup complete!")
        print("Username: admin")
        print("Password: admin123")
        print("\n⚠️  IMPORTANT: Change these credentials after first login!")
    else:
        print("\n❌ Failed to create admin user.")
        sys.exit(1)
