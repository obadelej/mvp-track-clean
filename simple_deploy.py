#!/usr/bin/env python3
"""
Simple Heroku Deployment
Direct approach to deploy missing photos
"""

import subprocess

def main():
    print("🚀 Simple Heroku Deployment")
    print("=" * 40)
    
    print("📋 Let's try the simplest approach:")
    print("1. Set the correct Heroku remote")
    print("2. Push directly to Heroku")
    print()
    
    # Set the correct Heroku remote
    print("🔧 Setting Heroku remote...")
    result = subprocess.run([
        'git', 'remote', 'set-url', 'heroku', 'https://git.heroku.com/mvp473-f34cf7f12d18.git'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Heroku remote set successfully")
    else:
        print(f"❌ Error setting remote: {result.stderr}")
        return
    
    # Try to push
    print("\n📤 Pushing to Heroku...")
    print("This will prompt for your Heroku credentials...")
    
    result = subprocess.run([
        'git', 'push', 'heroku', 'main'
    ], capture_output=True, text=True)
    
    if result.returncode == 0:
        print("✅ Successfully deployed to Heroku!")
        print("🌐 App URL: https://mvp473-f34cf7f12d18.herokuapp.com")
        
        # Verify deployment
        print("\n🔍 Verifying deployment...")
        verify_deployment()
    else:
        print(f"❌ Deployment failed: {result.stderr}")
        print("\n💡 Try using Heroku Dashboard method instead:")
        print("1. Go to: https://dashboard.heroku.com")
        print("2. Find your app: mvp473-f34cf7f12d18")
        print("3. Go to 'Deploy' tab")
        print("4. Connect GitHub repository")
        print("5. Deploy main branch")

def verify_deployment():
    """Verify the deployment was successful"""
    print("📸 Testing photo accessibility...")
    
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    test_photos = [
        '/static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg',
        '/static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg',
        '/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg'
    ]
    
    accessible_count = 0
    for photo_path in test_photos:
        full_url = f"{remote_url}{photo_path}"
        try:
            result = subprocess.run(['curl', '-I', '-s', full_url], capture_output=True, text=True, timeout=10)
            if '200 OK' in result.stdout:
                print(f"  ✅ {photo_path.split('/')[-1]}")
                accessible_count += 1
            else:
                print(f"  ❌ {photo_path.split('/')[-1]}")
        except Exception as e:
            print(f"  ❌ {photo_path.split('/')[-1]} - Error: {e}")
    
    print(f"\n📊 Results: {accessible_count}/{len(test_photos)} photos accessible")
    
    if accessible_count == len(test_photos):
        print("🎉 ALL MISSING PHOTOS NOW ACCESSIBLE!")
        print("Photo management system should show 0 missing photos!")
    else:
        print("⚠️  Some photos may not be accessible yet.")

if __name__ == "__main__":
    main()
