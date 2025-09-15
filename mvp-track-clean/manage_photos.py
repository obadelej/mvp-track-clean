#!/usr/bin/env python3
"""
Photo Management Script for Heroku Deployments

This script helps you manage photos across Heroku restarts by:
1. Backing up photos to local files
2. Restoring photos from backup files
3. Checking photo status
4. Uploading photos to Heroku

Usage:
    python manage_photos.py backup    # Backup all photos
    python manage_photos.py restore   # Restore all photos
    python manage_photos.py status    # Check photo status
    python manage_photos.py upload    # Upload photos to Heroku
"""

import sys
import os
import subprocess
from app import create_app
from app.services.photo_backup import backup_all_photos, restore_all_photos, get_photo_status

def main():
    if len(sys.argv) < 2:
        print("Usage: python manage_photos.py [backup|restore|status|upload]")
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    # Create Flask app context
    app = create_app()
    
    with app.app_context():
        if command == 'backup':
            print("🔄 Backing up all photos...")
            backup_info = backup_all_photos()
            print(f"✅ Backed up {len(backup_info)} photos successfully!")
            
        elif command == 'restore':
            print("🔄 Restoring all photos...")
            success = restore_all_photos()
            if success:
                print("✅ Photos restored successfully!")
            else:
                print("❌ Failed to restore photos")
                
        elif command == 'status':
            print("📊 Checking photo status...")
            status = get_photo_status()
            print(f"Total photos: {status['total_photos']}")
            print(f"Existing photos: {len(status['existing_photos'])}")
            print(f"Missing photos: {len(status['missing_photos'])}")
            
            if status['missing_photos']:
                print("\n❌ Missing photos:")
                for photo in status['missing_photos']:
                    print(f"  - {photo['name']}: {photo['path']}")
            else:
                print("\n✅ All photos are present!")
                
        elif command == 'upload':
            print("🚀 Uploading photos to Heroku...")
            upload_photos_to_heroku()
            
        else:
            print(f"Unknown command: {command}")
            print("Usage: python manage_photos.py [backup|restore|status|upload]")
            sys.exit(1)

def upload_photos_to_heroku():
    """Upload photos to Heroku using git"""
    try:
        # First backup photos
        print("📦 Creating backup...")
        backup_all_photos()
        
        # Add all files to git
        print("📝 Adding files to git...")
        subprocess.run(['git', 'add', '.'], check=True)
        
        # Commit changes
        print("💾 Committing changes...")
        subprocess.run(['git', 'commit', '-m', 'Update photos and backup'], check=True)
        
        # Push to Heroku
        print("🚀 Pushing to Heroku...")
        subprocess.run(['git', 'push', 'heroku', 'main'], check=True)
        
        print("✅ Photos uploaded to Heroku successfully!")
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Error uploading to Heroku: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()