#!/usr/bin/env python3
"""
Script to create an admin user for the MVP Track App
Run this script after deploying to Heroku or setting up your local database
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
    print("Make sure you're running this script from the project root directory")
    sys.exit(1)

def create_admin_user(username, password, role='admin'):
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

def main():
    print("🔧 MVP Track App - Admin User Creation Tool")
    print("=" * 50)
    
    # List current users
    list_all_users()
    
    # Get user input
    print("\nEnter admin user details:")
    username = input("Username (default: admin): ").strip() or "admin"
    password = input("Password (default: admin123): ").strip() or "admin123"
    
    print(f"\nCreating admin user '{username}'...")
    
    # Create the admin user
    success = create_admin_user(username, password)
    
    if success:
        print("\n🎉 Admin user setup complete!")
        print(f"Username: {username}")
        print("Password: [hidden]")
        print("\nYou can now log in to the application with these credentials.")
    else:
        print("\n❌ Failed to create admin user. Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
