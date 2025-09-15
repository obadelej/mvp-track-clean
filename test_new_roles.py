#!/usr/bin/env python3
"""
Script to test the new user roles by creating a test user with the 'director' role
"""

import os
import sys
from datetime import datetime, timezone

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, User
from werkzeug.security import generate_password_hash

def test_new_roles():
    """Test the new user roles by creating a test user"""
    
    with app.app_context():
        # Check if test user already exists
        test_user = User.query.filter_by(username='test_director').first()
        
        if test_user:
            print(f"✅ Test user 'test_director' already exists with role: {test_user.role}")
            return
        
        # Create test user with director role
        new_user = User(
            username='test_director',
            password=generate_password_hash('test123'),
            role='director'
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        print("✅ Test user 'test_director' created successfully with role: director")
        print("   Username: test_director")
        print("   Password: test123")
        print("   Role: director")
        print("\nYou can now test the new role system by logging in with these credentials.")

if __name__ == '__main__':
    test_new_roles()
