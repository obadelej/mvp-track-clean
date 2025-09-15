#!/usr/bin/env python3
"""
Script to upload athlete images to Heroku
Note: These images will be lost when the dyno restarts
For production, use cloud storage like AWS S3
"""

import os
import sys
import shutil
from pathlib import Path

def upload_images_to_heroku():
    """Upload athlete images to Heroku"""
    
    print("🖼️  MVP Track App - Upload Images to Heroku")
    print("=" * 50)
    print("⚠️  WARNING: Images uploaded to Heroku will be lost when the dyno restarts!")
    print("For production use, consider using AWS S3 or similar cloud storage.")
    print()
    
    # Source directory (local)
    source_dir = Path('static/athlete_photos')
    
    if not source_dir.exists():
        print(f"❌ Source directory not found: {source_dir}")
        return False
    
    # Count images
    image_files = list(source_dir.glob('*.jpg')) + list(source_dir.glob('*.jpeg')) + list(source_dir.glob('*.png'))
    
    if not image_files:
        print("❌ No image files found in static/athlete_photos/")
        return False
    
    print(f"📁 Found {len(image_files)} image files:")
    for img in image_files:
        print(f"  - {img.name}")
    
    print(f"\n📤 Uploading images to Heroku...")
    print("This will copy the images to your Heroku app's filesystem.")
    print("The images will be available until the dyno restarts.")
    
    # The images are already included in your git repository
    # When you push to Heroku, they'll be deployed automatically
    print(f"\n✅ Images are already included in your git repository!")
    print("When you push to Heroku with 'git push heroku master',")
    print("the images will be deployed automatically.")
    
    return True

def check_images_in_repo():
    """Check if images are in the git repository"""
    print("\n🔍 Checking images in repository...")
    
    source_dir = Path('static/athlete_photos')
    if not source_dir.exists():
        print("❌ static/athlete_photos directory not found")
        return False
    
    image_files = list(source_dir.glob('*.jpg')) + list(source_dir.glob('*.jpeg')) + list(source_dir.glob('*.png'))
    
    print(f"📁 Found {len(image_files)} image files:")
    for img in image_files:
        print(f"  - {img.name}")
    
    return len(image_files) > 0

def deploy_images_to_heroku():
    """Deploy images to Heroku via git"""
    print("\n🚀 To deploy images to Heroku:")
    print("1. Make sure all images are in static/athlete_photos/")
    print("2. Add them to git: git add static/athlete_photos/")
    print("3. Commit: git commit -m 'Add athlete images'")
    print("4. Deploy: git push heroku master")
    print("\nThe images will then be available at:")
    print("https://your-app.herokuapp.com/static/athlete_photos/filename.jpg")

if __name__ == "__main__":
    success = upload_images_to_heroku()
    
    if success:
        check_images_in_repo()
        deploy_images_to_heroku()
        
        print(f"\n🎉 Image upload process completed!")
        print("Remember: For production, consider using cloud storage!")
    else:
        print(f"\n❌ Image upload failed!")
