#!/usr/bin/env python3
"""
Script to update Heroku database structure and migrate data
Run this after deploying to Heroku to ensure the database is properly set up
"""

import os
import subprocess
import sys

def run_heroku_command(command, app_name="mvp473"):
    """Run a Heroku command and return the result"""
    full_command = f"heroku {command} --app {app_name}"
    print(f"Running: {full_command}")
    
    try:
        result = subprocess.run(full_command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Success: {command}")
            return result.stdout
        else:
            print(f"❌ Error: {command}")
            print(f"Error output: {result.stderr}")
            return None
    except Exception as e:
        print(f"❌ Exception running {command}: {e}")
        return None

def create_database_tables():
    """Create all database tables on Heroku"""
    print("🗄️ Creating database tables...")
    
    # Use Flask-SQLAlchemy to create tables
    python_code = """
from app import app, db
with app.app_context():
    db.create_all()
    print("Database tables created successfully!")
"""
    
    result = run_heroku_command(f'run python -c "{python_code}"')
    
    if result:
        print("✅ Database tables created successfully!")
        return True
    else:
        print("❌ Failed to create database tables")
        return False

def create_default_users():
    """Create default users on Heroku"""
    print("👥 Creating default users...")
    
    python_code = """
from app import app, db, User
from werkzeug.security import generate_password_hash
from datetime import datetime, timezone

with app.app_context():
    # Create default users
    users = [
        ('admin', 'admin123', 'admin'),
        ('athlete', 'athlete123', 'athlete'),
        ('guest', 'guest123', 'guest')
    ]
    
    for username, password, role in users:
        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if not existing_user:
            hashed_password = generate_password_hash(password)
            new_user = User(username=username, password=hashed_password, role=role)
            db.session.add(new_user)
    
    db.session.commit()
    print("Default users created successfully!")
"""
    
    result = run_heroku_command(f'run python -c "{python_code}"')
    
    if result:
        print("✅ Default users created successfully!")
        return True
    else:
        print("❌ Failed to create default users")
        return False

def check_database_status():
    """Check the current database status"""
    print("🔍 Checking database status...")
    
    python_code = """
from app import app, db, User, Athlete

with app.app_context():
    # Check users
    user_count = User.query.count()
    print(f"Users in database: {user_count}")
    
    # Check athletes
    athlete_count = Athlete.query.count()
    print(f"Athletes in database: {athlete_count}")
    
    # List all tables
    print("\\nDatabase tables created successfully!")
"""
    
    result = run_heroku_command(f'run python -c "{python_code}"')
    
    if result:
        print("✅ Database status checked successfully!")
        return True
    else:
        print("❌ Failed to check database status")
        return False

def main():
    """Main function to update Heroku database"""
    print("🚀 Updating Heroku Database Structure")
    print("=" * 50)
    
    # Check if we're connected to Heroku
    print("Checking Heroku connection...")
    result = run_heroku_command("apps:info")
    if not result:
        print("❌ Not connected to Heroku. Please run 'heroku login' first.")
        return
    
    # Update database structure
    if create_database_tables():
        if create_default_users():
            check_database_status()
            print("\n🎉 Heroku database updated successfully!")
            print("\nYour app is now ready at: https://mvp473.herokuapp.com")
            print("\nDefault login credentials:")
            print("- Username: admin, Password: admin123")
            print("- Username: athlete, Password: athlete123")
            print("- Username: guest, Password: guest123")
        else:
            print("❌ Failed to create default users")
    else:
        print("❌ Failed to create database tables")

if __name__ == "__main__":
    main()
