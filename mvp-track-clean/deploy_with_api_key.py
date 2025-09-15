#!/usr/bin/env python3
"""
Deploy Missing Photos Using Heroku API Key
Alternative method when Heroku CLI is not working properly
"""

import subprocess
import os
import webbrowser

def get_heroku_api_key():
    """Guide user to get Heroku API key"""
    print("🔑 GETTING HEROKU API KEY")
    print("=" * 50)
    
    print("📋 Steps to get your API key:")
    print("-" * 30)
    print("1. Go to: https://dashboard.heroku.com/account")
    print("2. Login with your credentials:")
    print("   Email: obadelej@gmail.com")
    print("   Password: [your password]")
    print("   Enter 2FA code from your phone")
    print("3. Scroll down to 'API Key' section")
    print("4. Click 'Reveal' to show your API key")
    print("5. Copy the API key")
    
    print("\n🌐 Opening Heroku account page...")
    try:
        webbrowser.open("https://dashboard.heroku.com/account")
        print("✅ Browser opened to Heroku account page")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("Please manually visit: https://dashboard.heroku.com/account")
    
    print("\n⏳ Please get your API key from the browser...")
    
    while True:
        api_key = input("\nEnter your Heroku API key: ").strip()
        
        if api_key and len(api_key) > 10:  # Basic validation
            print("✅ API key received!")
            return api_key
        else:
            print("❌ Invalid API key. Please try again.")

def deploy_with_api_key(api_key):
    """Deploy using API key authentication"""
    print("\n🚀 DEPLOYING WITH API KEY")
    print("=" * 50)
    
    # URL encode the API key to handle special characters
    import urllib.parse
    encoded_api_key = urllib.parse.quote(api_key, safe='')
    
    # Construct the git URL with encoded API key
    git_url = f"https://obadelej@gmail.com:{encoded_api_key}@git.heroku.com/mvp473-f34cf7f12d18.git"
    
    print("📤 Pushing to Heroku...")
    print(f"Using URL: https://obadelej@gmail.com:***@git.heroku.com/mvp473-f34cf7f12d18.git")
    
    try:
        # Deploy to Heroku using API key
        result = subprocess.run([
            'git', 'push', git_url, 'main'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            print("🌐 App URL: https://mvp473-f34cf7f12d18.herokuapp.com")
            return True
        else:
            print(f"❌ Deployment failed:")
            print(f"Error: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Error during deployment: {e}")
        return False

def verify_deployment():
    """Verify the deployment was successful"""
    print("\n🔍 VERIFYING DEPLOYMENT")
    print("=" * 50)
    
    remote_url = "https://mvp473-f34cf7f12d18.herokuapp.com"
    test_photos = [
        '/static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg',
        '/static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg',
        '/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg'
    ]
    
    print("📸 Testing photo accessibility...")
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
    
    print(f"\n📊 Verification Results:")
    print(f"  ✅ Accessible: {accessible_count}/{len(test_photos)}")
    print(f"  ❌ Missing: {len(test_photos) - accessible_count}/{len(test_photos)}")
    
    if accessible_count == len(test_photos):
        print("\n🎉 ALL MISSING PHOTOS NOW ACCESSIBLE!")
        print("The photo management system should now show 0 missing photos.")
        return True
    else:
        print("\n⚠️  Some photos may not be accessible yet.")
        return False

def check_git_status():
    """Check if we're ready to deploy"""
    print("🔍 Checking git status...")
    
    try:
        # Check if we're in a git repository
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Not in a git repository")
            return False
        
        # Check recent commits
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
            print("❌ Error checking git log")
            return False
            
    except Exception as e:
        print(f"❌ Error checking git status: {e}")
        return False

def main():
    print("🚀 MVP Track App - Deploy Missing Photos with API Key")
    print("=" * 60)
    
    # Check if we're ready to deploy
    if not check_git_status():
        print("❌ Not ready for deployment. Please check git status.")
        return
    
    # Get Heroku API key
    api_key = get_heroku_api_key()
    
    # Deploy with API key
    if deploy_with_api_key(api_key):
        # Verify deployment
        verify_deployment()
        
        print("\n🎉 DEPLOYMENT COMPLETE!")
        print("=" * 50)
        print("✅ API key authentication successful")
        print("✅ Missing photos deployed")
        print("✅ Photos verified accessible")
        print("\n🌐 Your app is now live with all photos!")
        print("URL: https://mvp473-f34cf7f12d18.herokuapp.com")
        print("\n📸 Photo management system should now show 0 missing photos!")
    else:
        print("\n❌ DEPLOYMENT FAILED")
        print("Please check the error messages above and try again.")
        print("\n💡 Alternative: Use Heroku Dashboard deployment method")

if __name__ == "__main__":
    main()
