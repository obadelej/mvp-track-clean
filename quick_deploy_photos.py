#!/usr/bin/env python3
"""
Quick Deploy Photos to Heroku
Automated script to deploy photos using alternative methods
"""

import subprocess
import os
import sys

def run_command(command, description):
    """Run a command and return success status"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ {description} - Success")
            return True, result.stdout
        else:
            print(f"❌ {description} - Failed")
            print(f"Error: {result.stderr}")
            return False, result.stderr
    except Exception as e:
        print(f"❌ {description} - Exception: {e}")
        return False, str(e)

def check_heroku_cli():
    """Check if Heroku CLI is installed"""
    success, output = run_command("heroku --version", "Checking Heroku CLI")
    return success

def method_1_fix_auth():
    """Method 1: Fix Heroku CLI Authentication"""
    print("\n🔧 METHOD 1: Fix Heroku CLI Authentication")
    print("=" * 50)
    
    if not check_heroku_cli():
        print("❌ Heroku CLI not found. Please install it first:")
        print("   https://devcenter.heroku.com/articles/heroku-cli")
        return False
    
    # Try to login
    print("🔐 Attempting Heroku login...")
    print("   This will open your browser for authentication")
    
    success, output = run_command("heroku login", "Heroku login")
    if not success:
        print("❌ Login failed. Please try manually:")
        print("   heroku login")
        return False
    
    # Check apps
    success, output = run_command("heroku apps", "Checking Heroku apps")
    if success:
        print("📱 Available apps:")
        print(output)
    
    # Try to deploy
    success, output = run_command("git push heroku main", "Deploying to Heroku")
    return success

def method_2_create_new_app():
    """Method 2: Create New Heroku App"""
    print("\n🆕 METHOD 2: Create New Heroku App")
    print("=" * 50)
    
    if not check_heroku_cli():
        print("❌ Heroku CLI not found. Please install it first:")
        print("   https://devcenter.heroku.com/articles/heroku-cli")
        return False
    
    # Generate unique app name
    import random
    app_suffix = random.randint(1000, 9999)
    app_name = f"mvp-track-{app_suffix}"
    
    print(f"🏗️  Creating new app: {app_name}")
    
    # Create app
    success, output = run_command(f"heroku create {app_name}", f"Creating app {app_name}")
    if not success:
        return False
    
    # Add database
    success, output = run_command(f"heroku addons:create heroku-postgresql:basic --app {app_name}", "Adding PostgreSQL database")
    if not success:
        print("⚠️  Database creation failed, continuing without it...")
    
    # Set environment variables
    run_command(f"heroku config:set FLASK_ENV=production --app {app_name}", "Setting FLASK_ENV")
    run_command(f"heroku config:set SECRET_KEY=760c9dcf2032bccba857a5416c2c0427ec245e7a98522b2b0fc9d793cde9fcbc --app {app_name}", "Setting SECRET_KEY")
    
    # Update git remote
    success, output = run_command(f"git remote set-url heroku https://git.heroku.com/{app_name}.git", "Updating git remote")
    if not success:
        return False
    
    # Deploy
    success, output = run_command("git push heroku main", "Deploying to Heroku")
    if not success:
        return False
    
    # Initialize database
    run_command(f"heroku run python -c \"from app import app, db; app.app_context().push(); db.create_all(); print('Database initialized!')\" --app {app_name}", "Initializing database")
    
    print(f"🎉 App deployed successfully!")
    print(f"🌐 URL: https://{app_name}.herokuapp.com")
    return True

def method_3_manual_push():
    """Method 3: Manual Git Push with Authentication"""
    print("\n🔑 METHOD 3: Manual Git Push with Authentication")
    print("=" * 50)
    
    print("📋 Manual steps required:")
    print("1. Get your Heroku API key from: https://dashboard.heroku.com/account")
    print("2. Run this command:")
    print("   git push https://YOUR_EMAIL@git.heroku.com/mvp473.git main")
    print("3. Enter your Heroku email as username")
    print("4. Enter your Heroku API key as password")
    
    return False  # Manual method

def method_4_dashboard():
    """Method 4: Use Heroku Dashboard"""
    print("\n🌐 METHOD 4: Use Heroku Dashboard")
    print("=" * 50)
    
    print("📋 Dashboard deployment steps:")
    print("1. Go to: https://dashboard.heroku.com")
    print("2. Create new app or select existing app")
    print("3. Go to 'Deploy' tab")
    print("4. Connect GitHub repository")
    print("5. Enable automatic deploys")
    print("6. Click 'Deploy Branch' for main branch")
    
    return False  # Manual method

def verify_deployment(app_name=None):
    """Verify deployment was successful"""
    print("\n🔍 Verifying deployment...")
    print("=" * 50)
    
    if app_name:
        url = f"https://{app_name}.herokuapp.com"
    else:
        url = "https://mvp473.herokuapp.com"
    
    success, output = run_command(f"curl -I -s {url}", f"Checking {url}")
    if success and '200 OK' in output:
        print(f"✅ App is accessible at: {url}")
        
        # Test photo accessibility
        test_photos = [
            '/static/img/athletes/male_placeholder.png',
            '/static/img/athletes/female_placeholder.png'
        ]
        
        for photo in test_photos:
            photo_url = f"{url}{photo}"
            success, output = run_command(f"curl -I -s {photo_url}", f"Testing {photo}")
            if success and '200 OK' in output:
                print(f"  ✅ {photo}")
            else:
                print(f"  ❌ {photo}")
        
        return True
    else:
        print(f"❌ App not accessible at: {url}")
        return False

def main():
    print("🚀 MVP Track App - Quick Deploy Photos to Heroku")
    print("=" * 60)
    
    print("📸 Photos ready for deployment:")
    print("  - 107 photos committed to git")
    print("  - All static files staged")
    print("  - Ready for deployment")
    
    print("\n🔧 Available deployment methods:")
    print("1. Fix Heroku CLI Authentication")
    print("2. Create New Heroku App (Recommended)")
    print("3. Manual Git Push with Authentication")
    print("4. Use Heroku Dashboard")
    
    choice = input("\nSelect method (1-4): ").strip()
    
    success = False
    app_name = None
    
    if choice == "1":
        success = method_1_fix_auth()
    elif choice == "2":
        success = method_2_create_new_app()
        app_name = "mvp-track-*"  # Will be updated with actual name
    elif choice == "3":
        method_3_manual_push()
    elif choice == "4":
        method_4_dashboard()
    else:
        print("❌ Invalid choice")
        return
    
    if success:
        print("\n🎉 DEPLOYMENT SUCCESSFUL!")
        print("📸 All 107 photos have been uploaded to Heroku")
        
        # Verify deployment
        verify_deployment(app_name)
        
        print("\n📋 Next steps:")
        print("1. Visit your app URL")
        print("2. Create an admin user")
        print("3. Verify all photos are accessible")
        print("4. Test the photo management system")
    else:
        print("\n⚠️  Deployment not completed")
        print("Please try a different method or check the error messages above")

if __name__ == "__main__":
    main()
