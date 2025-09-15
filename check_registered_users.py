#!/usr/bin/env python3
"""
Script to check all registered users in the MVP Track and Field Club system
"""

import os
import sys

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app, db
    from app.models.user import User
    app = create_app()
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def check_registered_users():
    """Check all registered users in the system"""
    
    print("👥 MVP Track App - Registered Users Check")
    print("=" * 50)
    
    with app.app_context():
        users = User.query.order_by(User.created_at.desc()).all()
        
        print(f"📊 Total registered users: {len(users)}")
        print()
        
        # Count by role
        role_counts = {}
        for user in users:
            role = user.role
            role_counts[role] = role_counts.get(role, 0) + 1
        
        print("📈 Users by role:")
        for role, count in role_counts.items():
            print(f"  - {role.title()}: {count}")
        
        print(f"\n👤 All registered users:")
        print("-" * 50)
        
        for i, user in enumerate(users, 1):
            created_date = user.created_at.strftime('%Y-%m-%d %H:%M') if user.created_at else 'N/A'
            print(f"{i:2d}. {user.username:<20} | {user.role:<10} | {created_date}")
        
        print(f"\n🌐 Access the Users page at:")
        print(f"   https://mvp473-f34cf7f12d18.herokuapp.com/users")
        print(f"\n🔑 Login as admin:")
        print(f"   Username: admin")
        print(f"   Password: admin123")

if __name__ == "__main__":
    check_registered_users()
