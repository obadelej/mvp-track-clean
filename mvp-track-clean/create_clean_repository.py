#!/usr/bin/env python3
"""
Create Clean Repository
Create a new GitHub repository without sensitive files
"""

import subprocess
import webbrowser
import os
import shutil

def create_new_github_repository():
    """Guide user to create a new GitHub repository"""
    print("🆕 CREATE NEW GITHUB REPOSITORY")
    print("=" * 50)
    
    print("📋 Steps to create a new clean repository:")
    print("-" * 30)
    print("1. Go to: https://github.com/new")
    print("2. Repository name: mvp-track-clean (or any name you prefer)")
    print("3. Description: MVP Track App - Clean Version")
    print("4. Make it Public or Private (your choice)")
    print("5. DON'T initialize with README, .gitignore, or license")
    print("6. Click 'Create repository'")
    print("7. Copy the repository URL")
    
    print("\n🌐 Opening GitHub new repository page...")
    try:
        webbrowser.open("https://github.com/new")
        print("✅ Browser opened to GitHub new repository page")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("Please manually visit: https://github.com/new")
    
    return input("\nEnter your new GitHub repository URL: ").strip()

def create_clean_copy():
    """Create a clean copy of the project without sensitive files"""
    print("\n🧹 CREATING CLEAN PROJECT COPY")
    print("=" * 50)
    
    # Create a temporary clean directory
    clean_dir = "mvp-track-clean"
    
    if os.path.exists(clean_dir):
        shutil.rmtree(clean_dir)
    
    print(f"📁 Creating clean copy in: {clean_dir}")
    
    # Copy all files except sensitive ones
    sensitive_files = [
        'credentials.json',
        'token.pickle',
        'email.env',
        '473_mail.env',
        '.env'
    ]
    
    sensitive_dirs = [
        '.git',
        '__pycache__',
        '.mvpenv',
        'venv'
    ]
    
    os.makedirs(clean_dir, exist_ok=True)
    
    for item in os.listdir('.'):
        if item in sensitive_files or item in sensitive_dirs:
            print(f"  ⚠️  Skipping sensitive: {item}")
            continue
        
        if os.path.isfile(item):
            shutil.copy2(item, clean_dir)
            print(f"  📄 Copied: {item}")
        elif os.path.isdir(item):
            shutil.copytree(item, os.path.join(clean_dir, item))
            print(f"  📁 Copied: {item}")
    
    print(f"✅ Clean copy created in: {clean_dir}")
    return clean_dir

def setup_clean_repository(clean_dir, repo_url):
    """Set up the clean repository"""
    print(f"\n🔧 SETTING UP CLEAN REPOSITORY")
    print("=" * 50)
    
    # Change to clean directory
    os.chdir(clean_dir)
    
    try:
        # Initialize git
        print("📁 Initializing git repository...")
        subprocess.run(['git', 'init'], check=True)
        
        # Add all files
        print("📁 Adding all files...")
        subprocess.run(['git', 'add', '.'], check=True)
        
        # Commit
        print("💾 Committing files...")
        subprocess.run(['git', 'commit', '-m', 'Initial commit: Clean MVP Track App with missing photos'], check=True)
        
        # Add remote
        print("🔗 Adding remote repository...")
        subprocess.run(['git', 'remote', 'add', 'origin', repo_url], check=True)
        
        # Push to GitHub
        print("📤 Pushing to GitHub...")
        result = subprocess.run(['git', 'push', '-u', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully pushed to GitHub!")
            return True
        else:
            print(f"❌ Push failed: {result.stderr}")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        # Change back to original directory
        os.chdir('..')

def open_heroku_dashboard():
    """Open Heroku Dashboard"""
    print("\n🌐 Opening Heroku Dashboard...")
    try:
        webbrowser.open("https://dashboard.heroku.com")
        print("✅ Browser opened to Heroku Dashboard")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")

def heroku_deployment_steps():
    """Provide Heroku deployment steps"""
    print("\n📋 HEROKU DEPLOYMENT STEPS")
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
    print("3. Search for your new clean repository")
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
    
    import subprocess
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
    print("🚀 MVP Track App - Create Clean Repository")
    print("=" * 60)
    
    print("📋 Current Status:")
    print("✅ Missing photos created and committed to git")
    print("❌ GitHub blocking push due to secrets in history")
    print("💡 Solution: Create new clean repository")
    print()
    
    # Step 1: Create new GitHub repository
    repo_url = create_new_github_repository()
    
    if not repo_url:
        print("❌ Repository URL is required")
        return
    
    # Step 2: Create clean copy
    clean_dir = create_clean_copy()
    
    # Step 3: Set up clean repository
    if setup_clean_repository(clean_dir, repo_url):
        print("\n🎉 CLEAN REPOSITORY CREATED!")
        print("=" * 50)
        print("✅ Clean code without sensitive files")
        print("✅ Code pushed to GitHub")
        print("✅ Repository ready for Heroku deployment")
        print()
        print(f"🌐 Repository: {repo_url}")
        
        # Step 4: Open Heroku Dashboard
        open_heroku_dashboard()
        
        # Step 5: Provide deployment instructions
        heroku_deployment_steps()
        
        print("\n⏳ After completing the Heroku deployment steps above...")
        input("Press Enter when you've completed the deployment...")
        
        # Step 6: Verify deployment
        if verify_deployment():
            print("\n🎉 DEPLOYMENT SUCCESSFUL!")
            print("=" * 50)
            print("✅ Clean repository created")
            print("✅ Code pushed to GitHub")
            print("✅ Missing photos deployed")
            print("✅ Photos verified accessible")
            print("✅ Photo management system should show 0 missing photos")
            print("\n🌐 Your app is now live with all photos!")
            print("URL: https://mvp473-f34cf7f12d18.herokuapp.com")
        else:
            print("\n⚠️  DEPLOYMENT INCOMPLETE")
            print("Please follow the Heroku deployment steps above.")
    else:
        print("\n❌ FAILED TO CREATE CLEAN REPOSITORY")
        print("Please check the error messages above")

if __name__ == "__main__":
    main()
