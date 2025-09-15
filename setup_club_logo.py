#!/usr/bin/env python3
"""
Script to initialize club logo setting in the database
This ensures the logo selection persists across deployments
"""

import os
import sys

# Add the app directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.club_settings import ClubSettings

def setup_club_logo():
    """Initialize club logo setting in database"""
    
    # Create app context
    app = create_app()
    
    with app.app_context():
        try:
            # Check if club_logo setting already exists
            existing_setting = ClubSettings.query.filter_by(setting_key='club_logo').first()
            
            if existing_setting:
                print(f"✅ Club logo setting already exists: {existing_setting.setting_value}")
                
                # Verify the logo file exists
                logo_path = existing_setting.setting_value
                full_path = os.path.join('static', logo_path)
                
                if os.path.exists(full_path):
                    print(f"✅ Logo file exists: {full_path}")
                else:
                    print(f"⚠️  Logo file not found: {full_path}")
                    print("Resetting to default logo...")
                    
                    # Reset to default logo
                    default_logo = 'img/logos/mvp_logo2.png'
                    ClubSettings.set_setting('club_logo', default_logo)
                    print(f"✅ Reset to default logo: {default_logo}")
            else:
                print("📝 Creating club logo setting...")
                
                # Set default logo
                default_logo = 'img/logos/mvp_logo2.png'
                ClubSettings.set_setting('club_logo', default_logo)
                print(f"✅ Club logo setting created with default: {default_logo}")
            
            # Verify the setting was created/updated
            final_setting = ClubSettings.query.filter_by(setting_key='club_logo').first()
            if final_setting:
                print(f"✅ Final club logo setting: {final_setting.setting_value}")
            else:
                print("❌ Failed to create club logo setting")
                return False
            
            return True
            
        except Exception as e:
            print(f"❌ Error setting up club logo: {e}")
            return False

def verify_photo_directories():
    """Verify that all necessary photo directories exist"""
    
    directories = [
        'static/img/logos',
        'static/img/management',
        'static/img/athletes',
        'static/news_photos'
    ]
    
    print("\n📁 Verifying photo directories...")
    
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ {directory} exists")
        else:
            print(f"📁 Creating {directory}...")
            os.makedirs(directory, exist_ok=True)
            print(f"✅ {directory} created")

def main():
    """Main function"""
    print("🚀 Setting up club logo persistence...")
    
    # Verify photo directories
    verify_photo_directories()
    
    # Setup club logo setting
    if setup_club_logo():
        print("\n🎉 Club logo setup completed successfully!")
        print("📋 The logo selection will now persist across deployments.")
    else:
        print("\n❌ Club logo setup failed!")
        return 1
    
    return 0

if __name__ == '__main__':
    exit(main())
