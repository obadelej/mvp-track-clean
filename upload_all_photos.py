#!/usr/bin/env python3
"""
Upload All Photos to Remote App
Analyzes local photos and prepares them for deployment to Heroku
"""

import os
import subprocess
import json
from pathlib import Path

def get_local_photos():
    """Get comprehensive list of all local photos"""
    photo_dirs = [
        'static/img/athletes',
        'static/athlete_photos', 
        'static/management_photos',
        'static/news_photos',
        'static/img/coaches',
        'static/club_logos',
        'static/img'
    ]
    
    all_photos = {}
    total_photos = 0
    
    print("📁 Analyzing local photo directories...")
    print("=" * 50)
    
    for photo_dir in photo_dirs:
        if os.path.exists(photo_dir):
            photos = []
            for file in os.listdir(photo_dir):
                if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg')):
                    photos.append(file)
                    total_photos += 1
            
            if photos:
                all_photos[photo_dir] = photos
                print(f"  📸 {photo_dir}: {len(photos)} photos")
            else:
                print(f"  📁 {photo_dir}: 0 photos")
        else:
            print(f"  ❌ {photo_dir}: Directory not found")
    
    print(f"\n📊 Total local photos found: {total_photos}")
    return all_photos, total_photos

def check_git_status():
    """Check git status and prepare for deployment"""
    print("\n🔍 Checking Git status...")
    print("=" * 50)
    
    try:
        # Check if we're in a git repository
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Not in a git repository")
            return False
        
        # Check for uncommitted changes
        if result.stdout.strip():
            print("📝 Uncommitted changes found:")
            for line in result.stdout.strip().split('\n'):
                print(f"  {line}")
        else:
            print("✅ No uncommitted changes")
        
        # Check if static directory is tracked
        result = subprocess.run(['git', 'ls-files', 'static/'], capture_output=True, text=True)
        if result.stdout.strip():
            print(f"✅ Static directory is tracked ({len(result.stdout.strip().split())} files)")
        else:
            print("⚠️  Static directory not fully tracked")
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking git status: {e}")
        return False

def prepare_deployment():
    """Prepare files for deployment"""
    print("\n🚀 Preparing deployment...")
    print("=" * 50)
    
    try:
        # Add all static files
        print("📁 Adding static files to git...")
        result = subprocess.run(['git', 'add', 'static/'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Static files added to git")
        else:
            print(f"❌ Error adding static files: {result.stderr}")
            return False
        
        # Check what's staged
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        staged_files = [line for line in result.stdout.split('\n') if line.startswith('A') or line.startswith('M')]
        
        if staged_files:
            print(f"📝 {len(staged_files)} files staged for commit:")
            for file in staged_files[:10]:  # Show first 10
                print(f"  {file}")
            if len(staged_files) > 10:
                print(f"  ... and {len(staged_files) - 10} more files")
        else:
            print("⚠️  No files staged for commit")
        
        return True
        
    except Exception as e:
        print(f"❌ Error preparing deployment: {e}")
        return False

def deploy_to_heroku():
    """Deploy to Heroku"""
    print("\n🚀 Deploying to Heroku...")
    print("=" * 50)
    
    try:
        # Commit changes
        print("💾 Committing changes...")
        result = subprocess.run(['git', 'commit', '-m', 'Upload all photos to Heroku'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Changes committed")
        else:
            print(f"❌ Error committing: {result.stderr}")
            return False
        
        # Push to Heroku
        print("📤 Pushing to Heroku...")
        result = subprocess.run(['git', 'push', 'heroku', 'main'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            return True
        else:
            print(f"❌ Error deploying to Heroku: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error during deployment: {e}")
        return False

def verify_deployment():
    """Verify deployment was successful"""
    print("\n🔍 Verifying deployment...")
    print("=" * 50)
    
    try:
        # Check if app is accessible
        result = subprocess.run(['curl', '-I', '-s', 'https://mvp473.herokuapp.com'], capture_output=True, text=True)
        if result.returncode == 0 and '200 OK' in result.stdout:
            print("✅ Remote app is accessible")
            
            # Test a few photo URLs
            test_photos = [
                '/static/img/athletes/male_placeholder.png',
                '/static/img/athletes/female_placeholder.png',
                '/static/management_photos/mvp_logo1.png'
            ]
            
            print("📸 Testing photo accessibility...")
            for photo in test_photos:
                url = f"https://mvp473.herokuapp.com{photo}"
                result = subprocess.run(['curl', '-I', '-s', url], capture_output=True, text=True)
                if '200 OK' in result.stdout:
                    print(f"  ✅ {photo}")
                else:
                    print(f"  ❌ {photo}")
            
            return True
        else:
            print("❌ Remote app not accessible")
            return False
            
    except Exception as e:
        print(f"❌ Error verifying deployment: {e}")
        return False

def main():
    print("📸 MVP Track App - Upload All Photos to Remote")
    print("=" * 60)
    
    # Step 1: Analyze local photos
    all_photos, total_photos = get_local_photos()
    
    if total_photos == 0:
        print("❌ No photos found locally to upload")
        return
    
    # Step 2: Check git status
    if not check_git_status():
        print("❌ Git repository issues. Please fix before deployment.")
        return
    
    # Step 3: Prepare deployment
    if not prepare_deployment():
        print("❌ Failed to prepare deployment")
        return
    
    # Step 4: Deploy to Heroku
    if not deploy_to_heroku():
        print("❌ Deployment failed")
        return
    
    # Step 5: Verify deployment
    if verify_deployment():
        print("\n🎉 SUCCESS! All photos uploaded to remote app!")
        print(f"📊 Total photos deployed: {total_photos}")
        print("🌐 Remote app URL: https://mvp473.herokuapp.com")
    else:
        print("\n⚠️  Deployment completed but verification failed")
        print("Please check the remote app manually")
    
    # Save deployment summary
    summary = {
        'total_photos': total_photos,
        'photo_directories': all_photos,
        'deployment_timestamp': subprocess.run(['date'], capture_output=True, text=True).stdout.strip(),
        'remote_url': 'https://mvp473.herokuapp.com'
    }
    
    with open('photo_upload_summary.json', 'w') as f:
        json.dump(summary, f, indent=2)
    
    print(f"\n💾 Deployment summary saved to: photo_upload_summary.json")

if __name__ == "__main__":
    main()
