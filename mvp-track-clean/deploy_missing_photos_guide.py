#!/usr/bin/env python3
"""
Deploy Missing Photos Guide
Provides multiple methods to deploy the missing photos to Heroku
"""

import subprocess
import os

def check_photos_ready():
    """Check if the missing photos are ready for deployment"""
    print("🔍 Checking if missing photos are ready for deployment...")
    
    missing_photos = [
        'static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg',
        'static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg',
        'static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg'
    ]
    
    ready_photos = []
    for photo in missing_photos:
        if os.path.exists(photo):
            ready_photos.append(photo)
            print(f"  ✅ {photo}")
        else:
            print(f"  ❌ {photo}")
    
    print(f"\n📊 Photos ready: {len(ready_photos)}/{len(missing_photos)}")
    return len(ready_photos) == len(missing_photos)

def check_git_status():
    """Check git status for the photos"""
    print("\n🔍 Checking git status...")
    
    try:
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            photo_changes = [line for line in lines if 'static/news_photos/' in line]
            
            if photo_changes:
                print("📝 Photo changes in git:")
                for change in photo_changes:
                    print(f"  {change}")
            else:
                print("✅ No photo changes pending")
            
            return len(photo_changes) > 0
        else:
            print(f"❌ Error checking git status: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Exception checking git status: {e}")
        return False

def check_git_commits():
    """Check recent git commits"""
    print("\n🔍 Checking recent git commits...")
    
    try:
        result = subprocess.run(['git', 'log', '--oneline', '-3'], capture_output=True, text=True)
        if result.returncode == 0:
            print("📝 Recent commits:")
            for line in result.stdout.strip().split('\n'):
                print(f"  {line}")
            
            # Check if missing photos commit exists
            if 'missing news photos' in result.stdout.lower():
                print("✅ Missing photos commit found!")
                return True
            else:
                print("⚠️  Missing photos commit not found")
                return False
        else:
            print(f"❌ Error checking git log: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Exception checking git log: {e}")
        return False

def provide_deployment_methods():
    """Provide different deployment methods"""
    print("\n🚀 DEPLOYMENT METHODS")
    print("=" * 50)
    
    print("\n📋 Method 1: Fix Heroku CLI Authentication (Recommended)")
    print("-" * 40)
    print("1. Install/Update Heroku CLI:")
    print("   https://devcenter.heroku.com/articles/heroku-cli")
    print("2. Login to Heroku:")
    print("   heroku login")
    print("3. Deploy:")
    print("   git push heroku main")
    
    print("\n📋 Method 2: Use Heroku Dashboard (Easiest)")
    print("-" * 40)
    print("1. Go to: https://dashboard.heroku.com")
    print("2. Find your app: mvp473-f34cf7f12d18")
    print("3. Go to 'Deploy' tab")
    print("4. Connect GitHub repository")
    print("5. Enable automatic deploys")
    print("6. Click 'Deploy Branch' for main branch")
    
    print("\n📋 Method 3: Manual Git Push with Credentials")
    print("-" * 40)
    print("1. Get your Heroku API key from:")
    print("   https://dashboard.heroku.com/account")
    print("2. Run this command:")
    print("   git push https://YOUR_EMAIL@git.heroku.com/mvp473-f34cf7f12d18.git main")
    print("3. Enter your Heroku email as username")
    print("4. Enter your Heroku API key as password")
    
    print("\n📋 Method 4: Create New Heroku App")
    print("-" * 40)
    print("1. Create new app:")
    print("   heroku create mvp-track-new")
    print("2. Add database:")
    print("   heroku addons:create heroku-postgresql:basic --app mvp-track-new")
    print("3. Set environment variables:")
    print("   heroku config:set FLASK_ENV=production --app mvp-track-new")
    print("   heroku config:set SECRET_KEY=760c9dcf2032bccba857a5416c2c0427ec245e7a98522b2b0fc9d793cde9fcbc --app mvp-track-new")
    print("4. Update git remote:")
    print("   git remote set-url heroku https://git.heroku.com/mvp-track-new.git")
    print("5. Deploy:")
    print("   git push heroku main")

def verify_deployment():
    """Provide verification steps"""
    print("\n🔍 VERIFICATION STEPS")
    print("=" * 50)
    
    print("After deployment, verify the photos are accessible:")
    print("1. Visit: https://mvp473-f34cf7f12d18.herokuapp.com")
    print("2. Check photo management system")
    print("3. Test these URLs:")
    print("   - https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg")
    print("   - https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg")
    print("   - https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg")
    
    print("\nExpected result: Photo management system should show 0 missing photos")

def main():
    print("📸 MVP Track App - Deploy Missing Photos Guide")
    print("=" * 60)
    
    # Check if photos are ready
    photos_ready = check_photos_ready()
    
    # Check git status
    git_changes = check_git_status()
    
    # Check git commits
    commits_ready = check_git_commits()
    
    print("\n📊 DEPLOYMENT READINESS")
    print("=" * 50)
    print(f"✅ Photos created: {'Yes' if photos_ready else 'No'}")
    print(f"✅ Git changes: {'Yes' if git_changes else 'No'}")
    print(f"✅ Commits ready: {'Yes' if commits_ready else 'No'}")
    
    if photos_ready and commits_ready:
        print("\n🎉 READY FOR DEPLOYMENT!")
        print("All missing photos are created and committed to git.")
        print("Choose one of the deployment methods below.")
    else:
        print("\n⚠️  NOT READY FOR DEPLOYMENT")
        if not photos_ready:
            print("❌ Missing photos need to be created")
        if not commits_ready:
            print("❌ Photos need to be committed to git")
    
    # Provide deployment methods
    provide_deployment_methods()
    
    # Provide verification steps
    verify_deployment()
    
    print("\n💡 RECOMMENDATION")
    print("=" * 50)
    print("Use Method 2 (Heroku Dashboard) - it's the easiest and doesn't require CLI setup.")
    print("Just connect your GitHub repository and deploy from the web interface.")

if __name__ == "__main__":
    main()
