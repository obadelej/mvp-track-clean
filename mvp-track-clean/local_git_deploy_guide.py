#!/usr/bin/env python3
"""
Local Git Deployment Guide
Deploy missing photos using local git repository (not GitHub)
"""

import subprocess
import webbrowser

def check_git_status():
    """Check current git status"""
    print("🔍 Checking git status...")
    try:
        result = subprocess.run(['git', 'status', '--porcelain'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Git repository is ready")
            return True
        else:
            print("❌ Git repository issues")
            return False
    except Exception as e:
        print(f"❌ Error checking git: {e}")
        return False

def check_heroku_remote():
    """Check Heroku remote configuration"""
    print("\n🔍 Checking Heroku remote...")
    try:
        result = subprocess.run(['git', 'remote', '-v'], capture_output=True, text=True)
        if result.returncode == 0:
            print("📋 Current remotes:")
            print(result.stdout)
            return True
        else:
            print("❌ Error checking remotes")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def setup_heroku_remote():
    """Set up Heroku remote"""
    print("\n🔧 Setting up Heroku remote...")
    try:
        # Remove existing heroku remote if it exists
        subprocess.run(['git', 'remote', 'remove', 'heroku'], capture_output=True)
        
        # Add correct Heroku remote
        result = subprocess.run([
            'git', 'remote', 'add', 'heroku', 'https://git.heroku.com/mvp473-f34cf7f12d18.git'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Heroku remote configured")
            return True
        else:
            print(f"❌ Error setting remote: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def try_direct_git_push():
    """Try direct git push to Heroku"""
    print("\n🚀 Attempting direct git push...")
    print("This will prompt for your Heroku credentials...")
    
    try:
        result = subprocess.run([
            'git', 'push', 'heroku', 'main'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            return True
        else:
            print(f"❌ Push failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def try_api_key_method():
    """Try API key method with proper URL encoding"""
    print("\n🔑 Trying API key method...")
    
    api_key = input("Enter your Heroku API key: ").strip()
    if not api_key:
        print("❌ API key required")
        return False
    
    try:
        # URL encode the API key
        import urllib.parse
        encoded_key = urllib.parse.quote(api_key, safe='')
        
        # Try push with encoded API key
        git_url = f"https://obadelej@gmail.com:{encoded_key}@git.heroku.com/mvp473-f34cf7f12d18.git"
        
        result = subprocess.run([
            'git', 'push', git_url, 'main'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully deployed with API key!")
            return True
        else:
            print(f"❌ API key method failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def create_github_repository():
    """Guide user to create GitHub repository"""
    print("\n📋 ALTERNATIVE: Create GitHub Repository")
    print("=" * 50)
    
    print("Since your app is not on GitHub, you can:")
    print("1. Create a GitHub repository")
    print("2. Push your local code to GitHub")
    print("3. Use Heroku Dashboard to deploy from GitHub")
    print()
    
    print("🔧 Steps to create GitHub repository:")
    print("-" * 30)
    print("1. Go to: https://github.com/new")
    print("2. Create a new repository (e.g., 'mvp-track-app')")
    print("3. Don't initialize with README (since you have existing code)")
    print("4. Copy the repository URL")
    print("5. Run these commands:")
    print("   git remote add origin https://github.com/YOUR_USERNAME/mvp-track-app.git")
    print("   git push -u origin main")
    print("6. Then use Heroku Dashboard to connect GitHub repository")

def verify_deployment():
    """Verify deployment was successful"""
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
    print("🚀 MVP Track App - Local Git Deployment Guide")
    print("=" * 60)
    
    print("📋 Current Status:")
    print("✅ Missing photos created and committed to git")
    print("✅ Local git repository ready")
    print("❌ App not on GitHub")
    print("❌ API key method having issues")
    print()
    
    # Check git status
    if not check_git_status():
        print("❌ Git repository issues. Please fix before deployment.")
        return
    
    # Check Heroku remote
    check_heroku_remote()
    
    # Set up Heroku remote
    if not setup_heroku_remote():
        print("❌ Failed to set up Heroku remote")
        return
    
    print("\n🎯 DEPLOYMENT OPTIONS:")
    print("=" * 50)
    print("1. Try direct git push (may prompt for credentials)")
    print("2. Try API key method")
    print("3. Create GitHub repository and use Dashboard")
    print()
    
    choice = input("Choose option (1, 2, or 3): ").strip()
    
    success = False
    
    if choice == "1":
        success = try_direct_git_push()
    elif choice == "2":
        success = try_api_key_method()
    elif choice == "3":
        create_github_repository()
        print("\nAfter creating GitHub repository, use Heroku Dashboard to deploy.")
        return
    else:
        print("❌ Invalid choice")
        return
    
    if success:
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        verify_deployment()
    else:
        print("\n❌ DEPLOYMENT FAILED")
        print("Try creating a GitHub repository and using the Dashboard method.")
        create_github_repository()

if __name__ == "__main__":
    main()
