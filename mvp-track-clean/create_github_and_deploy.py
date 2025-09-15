#!/usr/bin/env python3
"""
Create GitHub Repository and Deploy Missing Photos
Complete solution for deploying missing photos
"""

import webbrowser
import subprocess

def create_github_repository():
    """Guide user to create GitHub repository"""
    print("📋 CREATE GITHUB REPOSITORY")
    print("=" * 50)
    
    print("🔧 Steps to create GitHub repository:")
    print("-" * 30)
    print("1. Go to: https://github.com/new")
    print("2. Repository name: mvp-track-app (or any name you prefer)")
    print("3. Description: MVP Track App for 473 Track Club")
    print("4. Make it Public or Private (your choice)")
    print("5. DON'T initialize with README, .gitignore, or license")
    print("6. Click 'Create repository'")
    print("7. Copy the repository URL (it will look like:)")
    print("   https://github.com/obadelej/mvp-track-app.git")
    
    print("\n🌐 Opening GitHub new repository page...")
    try:
        webbrowser.open("https://github.com/new")
        print("✅ Browser opened to GitHub new repository page")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("Please manually visit: https://github.com/new")
    
    return input("\nEnter your new GitHub repository URL: ").strip()

def setup_github_remote(repo_url):
    """Set up GitHub remote"""
    print(f"\n🔧 Setting up GitHub remote: {repo_url}")
    
    try:
        # Remove existing origin remote
        subprocess.run(['git', 'remote', 'remove', 'origin'], capture_output=True)
        
        # Add new origin remote
        result = subprocess.run([
            'git', 'remote', 'add', 'origin', repo_url
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ GitHub remote configured")
            return True
        else:
            print(f"❌ Error setting remote: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def push_to_github():
    """Push code to GitHub"""
    print("\n📤 Pushing code to GitHub...")
    
    try:
        # Push to GitHub
        result = subprocess.run(['git', 'push', '-u', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully pushed to GitHub!")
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
    print("3. Search for your new repository name")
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
    print("🚀 MVP Track App - Create GitHub Repository & Deploy")
    print("=" * 60)
    
    print("📋 Current Status:")
    print("✅ Missing photos created and committed to git")
    print("✅ Heroku app exists: mvp473-f34cf7f12d18")
    print("❌ GitHub repository doesn't exist or not accessible")
    print()
    
    print("💡 SOLUTION: Create new GitHub repository and deploy via Dashboard")
    print()
    
    # Step 1: Create GitHub repository
    repo_url = create_github_repository()
    
    if not repo_url:
        print("❌ Repository URL is required")
        return
    
    # Step 2: Set up GitHub remote
    if not setup_github_remote(repo_url):
        print("❌ Failed to set up GitHub remote")
        return
    
    # Step 3: Push to GitHub
    if not push_to_github():
        print("❌ Failed to push to GitHub")
        return
    
    print("\n🎉 GitHub repository created and code pushed!")
    print(f"🌐 Repository: {repo_url}")
    
    # Step 4: Open Heroku Dashboard
    open_heroku_dashboard()
    
    # Step 5: Provide deployment instructions
    heroku_dashboard_steps()
    
    print("\n⏳ After completing the dashboard deployment steps above...")
    input("Press Enter when you've completed the deployment...")
    
    # Step 6: Verify deployment
    if verify_deployment():
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        print("=" * 50)
        print("✅ GitHub repository created")
        print("✅ Code pushed to GitHub")
        print("✅ Missing photos deployed")
        print("✅ Photos verified accessible")
        print("✅ Photo management system should show 0 missing photos")
        print("\n🌐 Your app is now live with all photos!")
        print("URL: https://mvp473-f34cf7f12d18.herokuapp.com")
    else:
        print("\n⚠️  DEPLOYMENT INCOMPLETE")
        print("Please follow the dashboard deployment steps above.")

if __name__ == "__main__":
    main()
