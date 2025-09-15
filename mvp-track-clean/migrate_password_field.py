#!/usr/bin/env python3
"""
Migration script to update password field size
"""

import os
import sys

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def migrate_password_field():
    """Update the password field size in the users table"""
    
    with app.app_context():
        try:
            # Execute SQL to alter the column
            with db.engine.connect() as conn:
                conn.execute(db.text("ALTER TABLE users ALTER COLUMN password TYPE VARCHAR(255)"))
                conn.commit()
            print("✅ Password field successfully updated to VARCHAR(255)")
            return True
        except Exception as e:
            print(f"❌ Error updating password field: {e}")
            return False

if __name__ == "__main__":
    print("🔧 MVP Track App - Password Field Migration")
    print("=" * 50)
    
    success = migrate_password_field()
    
    if success:
        print("\n🎉 Migration completed successfully!")
    else:
        print("\n❌ Migration failed.")
        sys.exit(1)
