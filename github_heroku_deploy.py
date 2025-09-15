#!/usr/bin/env python3
"""
GitHub + Heroku Dashboard Deployment
Deploy missing photos using existing GitHub repository
"""

import webbrowser
import subprocess

def check_github_status():
    """Check if code is pushed to GitHub"""
    print("🔍 Checking GitHub repository status...")
    
    try:
        # Check if we're up to date with GitHub
        result = subprocess.run(['git', 'status', '-uno'], capture_output=True, text=True)
        if result.returncode == 0:
            if "Your branch is up to date" in result.stdout:
                print("✅ Local repository is up to date with GitHub")
                return True
            elif "Your branch is ahead" in result.stdout:
                print("⚠️  Local repository is ahead of GitHub")
                print("Need to push latest changes to GitHub first")
                return False
            else:
                print("📋 Git status:")
                print(result.stdout)
                return False
        else:
            print("❌ Error checking git status")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def push_to_github():
    """Push latest changes to GitHub"""
    print("\n📤 Pushing latest changes to GitHub...")
    
    try:
        # Push to GitHub
        result = subprocess.run(['git', 'push', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully pushed to GitHub!")
            print("🌐 Repository: https://github.com/obadelej/473MVP")
            return True
        else:
            print(f"❌ Push to GitHub failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def open_heroku_dashboard():
    """Open Heroku Dashboard"""
    print("\n🌐 Opening Heroku Dashboard...")
    try:
        webbrowser.open("https://dashboard.heroku.com")
        print("✅ Browser opened to Heroku Dashboard")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("Please manually visit: https://dashboard.heroku.com")

def heroku_dashboard_steps():
    """Provide step-by-step Heroku Dashboard instructions"""
    print("\n📋 HEROKU DASHBOARD DEPLOYMENT STEPS")
    print("=" * 50)
    
    print("🔐 Step 1: Login to Heroku Dashboard")
    print("-" * 30)
    print("1. Use your credentials:")
    print("   Email: obadelej@gmail.com")
    print("   Password: [your password]")
    print("   Enter 2FA code from your phone")
    
    print("\n🏗️  Step 2: Find Your App")
    print("-" * 30)
    print("1. Look for your app: mvp473-f34cf7f12d18")
    print("2. Click on the app name")
    
    print("\n📤 Step 3: Deploy Tab")
    print("-" * 30)
    print("1. Click on the 'Deploy' tab")
    print("2. Scroll down to 'Deployment method'")
    
    print("\n🔗 Step 4: Connect GitHub")
    print("-" * 30)
    print("1. Click 'Connect to GitHub'")
    print("2. Authorize Heroku to access your GitHub")
    print("3. Search for: obadelej/473MVP")
    print("4. Click 'Connect' next to your repository")
    
    print("\n🚀 Step 5: Deploy")
    print("-" * 30)
    print("1. Select 'main' branch")
    print("2. Click 'Deploy Branch'")
    print("3. Wait for deployment to complete")
    
    print("\n✅ Step 6: Verify")
    print("-" * 30)
    print("1. Click 'View' to open your app")
    print("2. Check that photos are accessible")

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
    
    print(f"\n📊 Results: {accessible_count}/{len(test_photos)} photos accessible")
    
    if accessible_count == len(test_photos):
        print("\n🎉 ALL MISSING PHOTOS NOW ACCESSIBLE!")
        print("The photo management system should now show 0 missing photos!")
        return True
    else:
        print("\n⚠️  Some photos may not be accessible yet.")
        return False

def main():
    print("🚀 MVP Track App - GitHub + Heroku Dashboard Deployment")
    print("=" * 60)
    
    print("📋 Current Status:")
    print("✅ Missing photos created and committed to git")
    print("✅ GitHub repository exists: https://github.com/obadelej/473MVP")
    print("✅ Heroku app exists: mvp473-f34cf7f12d18")
    print()
    
    # Check GitHub status
    if not check_github_status():
        print("\n📤 Need to push latest changes to GitHub first...")
        if push_to_github():
            print("✅ GitHub is now up to date!")
        else:
            print("❌ Failed to push to GitHub. Please check your GitHub credentials.")
            return
    
    # Open Heroku Dashboard
    open_heroku_dashboard()
    
    # Provide step-by-step instructions
    heroku_dashboard_steps()
    
    print("\n⏳ After completing the dashboard deployment steps above...")
    input("Press Enter when you've completed the deployment...")
    
    # Check deployment status
    if verify_deployment():
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        print("=" * 50)
        print("✅ Missing photos deployed")
        print("✅ Photos verified accessible")
        print("✅ Photo management system should show 0 missing photos")
        print("\n🌐 Your app is now live with all photos!")
        print("URL: https://mvp473-f34cf7f12d18.herokuapp.com")
    else:
        print("\n⚠️  DEPLOYMENT INCOMPLETE")
        print("Please follow the dashboard deployment steps above.")
        print("The photos are ready in GitHub - just need to deploy them.")

if __name__ == "__main__":
    main()
