#!/usr/bin/env python3
"""
Deploy Missing Photos Using Environment Variables
Alternative method for Heroku deployment
"""

import subprocess
import os

def deploy_with_environment_variables():
    """Deploy using environment variables for authentication"""
    print("🚀 DEPLOYING WITH ENVIRONMENT VARIABLES")
    print("=" * 50)
    
    print("📋 This method will:")
    print("1. Set your Heroku credentials as environment variables")
    print("2. Use git push with the credentials")
    print("3. Deploy the missing photos")
    
    # Get API key from user
    api_key = input("\nEnter your Heroku API key: ").strip()
    
    if not api_key:
        print("❌ API key is required")
        return False
    
    try:
        # Set environment variables
        print("\n🔧 Setting environment variables...")
        os.environ['HEROKU_API_KEY'] = api_key
        
        # Try different deployment methods
        print("\n📤 Attempting deployment method 1...")
        
        # Method 1: Direct git push with credentials
        git_url = f"https://obadelej@gmail.com:{api_key}@git.heroku.com/mvp473-f34cf7f12d18.git"
        
        result = subprocess.run([
            'git', 'push', git_url, 'main'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            return True
        else:
            print(f"❌ Method 1 failed: {result.stderr}")
            
            # Method 2: Try with different URL format
            print("\n📤 Attempting deployment method 2...")
            
            result2 = subprocess.run([
                'git', 'push', 'https://git.heroku.com/mvp473-f34cf7f12d18.git', 'main'
            ], capture_output=True, text=True, env={**os.environ, 'GIT_ASKPASS': 'echo', 'GIT_USERNAME': 'obadelej@gmail.com', 'GIT_PASSWORD': api_key})
            
            if result2.returncode == 0:
                print("✅ Successfully deployed to Heroku!")
                return True
            else:
                print(f"❌ Method 2 failed: {result2.stderr}")
                
                # Method 3: Try with curl
                print("\n📤 Attempting deployment method 3...")
                return deploy_with_curl(api_key)
                
    except Exception as e:
        print(f"❌ Error during deployment: {e}")
        return False

def deploy_with_curl(api_key):
    """Try deployment using curl"""
    print("🔄 Trying curl-based deployment...")
    
    try:
        # This is a more complex method using curl to push to Heroku
        # For now, let's just return False and suggest alternative
        print("❌ Curl method not implemented")
        return False
    except Exception as e:
        print(f"❌ Curl method failed: {e}")
        return False

def suggest_alternative_methods():
    """Suggest alternative deployment methods"""
    print("\n💡 ALTERNATIVE DEPLOYMENT METHODS")
    print("=" * 50)
    
    print("Since the API key method is having issues, here are alternatives:")
    print()
    
    print("📋 Method 1: Heroku Dashboard (Recommended)")
    print("-" * 40)
    print("1. Go to: https://dashboard.heroku.com")
    print("2. Login with your credentials")
    print("3. Find your app: mvp473-f34cf7f12d18")
    print("4. Go to 'Deploy' tab")
    print("5. Connect GitHub repository")
    print("6. Enable automatic deploys")
    print("7. Click 'Deploy Branch' for main branch")
    print()
    
    print("📋 Method 2: Manual Git Commands")
    print("-" * 40)
    print("Try these commands manually:")
    print("git remote set-url heroku https://git.heroku.com/mvp473-f34cf7f12d18.git")
    print("git push heroku main")
    print()
    
    print("📋 Method 3: Create New App")
    print("-" * 40)
    print("1. Create a new Heroku app")
    print("2. Deploy to the new app")
    print("3. Update the URL references")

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

def main():
    print("🚀 MVP Track App - Deploy Missing Photos (Environment Variables)")
    print("=" * 70)
    
    # Try deployment with environment variables
    if deploy_with_environment_variables():
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        verify_deployment()
    else:
        print("\n❌ DEPLOYMENT FAILED")
        suggest_alternative_methods()
        
        # Still try to verify in case deployment worked
        print("\n🔍 Checking if deployment worked anyway...")
        verify_deployment()

if __name__ == "__main__":
    main()
