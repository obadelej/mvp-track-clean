#!/usr/bin/env python3
"""
Fix Sensitive Files and Deploy Missing Photos
Remove sensitive files and deploy to GitHub/Heroku
"""

import subprocess
import os

def remove_sensitive_files():
    """Remove sensitive files from git tracking"""
    print("🔒 REMOVING SENSITIVE FILES")
    print("=" * 50)
    
    sensitive_files = [
        'credentials.json',
        'token.pickle',
        '.env',
        'email.env',
        '473_mail.env'
    ]
    
    print("📋 Removing sensitive files from git tracking...")
    
    for file in sensitive_files:
        if os.path.exists(file):
            print(f"  🔒 Removing {file} from git tracking...")
            try:
                # Remove from git tracking but keep local file
                result = subprocess.run(['git', 'rm', '--cached', file], capture_output=True, text=True)
                if result.returncode == 0:
                    print(f"    ✅ {file} removed from git tracking")
                else:
                    print(f"    ⚠️  {file} not tracked by git")
            except Exception as e:
                print(f"    ❌ Error removing {file}: {e}")
        else:
            print(f"  📁 {file} not found (already removed or doesn't exist)")

def create_gitignore():
    """Create or update .gitignore to prevent sensitive files"""
    print("\n📝 Creating/updating .gitignore...")
    
    gitignore_content = """# Sensitive files
credentials.json
token.pickle
*.env
email.env
473_mail.env

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environment
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Database
*.db
*.sqlite3
"""
    
    try:
        with open('.gitignore', 'w') as f:
            f.write(gitignore_content)
        print("✅ .gitignore created/updated")
    except Exception as e:
        print(f"❌ Error creating .gitignore: {e}")

def commit_changes():
    """Commit the changes"""
    print("\n💾 Committing changes...")
    
    try:
        # Add .gitignore
        subprocess.run(['git', 'add', '.gitignore'], capture_output=True)
        
        # Commit changes
        result = subprocess.run([
            'git', 'commit', '-m', 'Remove sensitive files and add .gitignore'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Changes committed successfully")
            return True
        else:
            print(f"❌ Commit failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error committing: {e}")
        return False

def push_to_github():
    """Push to GitHub"""
    print("\n📤 Pushing to GitHub...")
    
    try:
        result = subprocess.run(['git', 'push', 'origin', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully pushed to GitHub!")
            return True
        else:
            print(f"❌ Push failed: {result.stderr}")
            return False
    except Exception as e:
        print(f"❌ Error pushing: {e}")
        return False

def open_heroku_dashboard():
    """Open Heroku Dashboard"""
    print("\n🌐 Opening Heroku Dashboard...")
    import webbrowser
    try:
        webbrowser.open("https://dashboard.heroku.com")
        print("✅ Browser opened to Heroku Dashboard")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")

def heroku_dashboard_steps():
    """Provide Heroku Dashboard deployment steps"""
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
    print("3. Search for: mvp-track-app")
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
    print("🚀 MVP Track App - Fix Sensitive Files & Deploy")
    print("=" * 60)
    
    print("📋 Current Status:")
    print("✅ Missing photos created and committed to git")
    print("✅ GitHub repository created: mvp-track-app")
    print("❌ GitHub blocked push due to sensitive files")
    print("❌ Need to remove sensitive files and redeploy")
    print()
    
    # Step 1: Remove sensitive files
    remove_sensitive_files()
    
    # Step 2: Create .gitignore
    create_gitignore()
    
    # Step 3: Commit changes
    if not commit_changes():
        print("❌ Failed to commit changes")
        return
    
    # Step 4: Push to GitHub
    if not push_to_github():
        print("❌ Failed to push to GitHub")
        return
    
    print("\n🎉 GitHub repository is now clean and ready!")
    print("🌐 Repository: https://github.com/obadelej/mvp-track-app")
    
    # Step 5: Open Heroku Dashboard
    open_heroku_dashboard()
    
    # Step 6: Provide deployment instructions
    heroku_dashboard_steps()
    
    print("\n⏳ After completing the dashboard deployment steps above...")
    input("Press Enter when you've completed the deployment...")
    
    # Step 7: Verify deployment
    if verify_deployment():
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        print("=" * 50)
        print("✅ Sensitive files removed")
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
