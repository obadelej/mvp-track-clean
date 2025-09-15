#!/usr/bin/env python3
"""
Script to update Albert's password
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

def update_user_password(username, new_password):
    """Update a user's password"""
    
    with app.app_context():
        try:
            # Find the user
            user = User.query.filter_by(username=username).first()
            
            if user:
                # Update the password
                user.password = generate_password_hash(new_password)
                db.session.commit()
                print(f"✅ Password updated successfully for user '{username}'")
                print(f"New password: {new_password}")
                return True
            else:
                print(f"❌ User '{username}' not found in database")
                return False
                
        except Exception as e:
            print(f"❌ Error updating password: {e}")
            db.session.rollback()
            return False

if __name__ == "__main__":
    print("🔧 MVP Track App - Password Update Tool")
    print("=" * 50)
    
    # Update Albert's password to a secure one
    new_password = "Albert123!"  # You can change this to whatever you want
    
    success = update_user_password("Albert", new_password)
    
    if success:
        print("\n🎉 Password update complete!")
        print("You can now log in with:")
        print(f"Username: Albert")
        print(f"Password: {new_password}")
    else:
        print("\n❌ Failed to update password.")
        sys.exit(1)
