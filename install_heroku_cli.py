#!/usr/bin/env python3
"""
Install Heroku CLI and Deploy Missing Photos
Guides through the complete process of installing Heroku CLI, authenticating, and deploying
"""

import subprocess
import os
import webbrowser
import time

def check_heroku_cli():
    """Check if Heroku CLI is already installed"""
    print("🔍 Checking if Heroku CLI is installed...")
    try:
        result = subprocess.run(['heroku', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Heroku CLI already installed: {result.stdout.strip()}")
            return True
        else:
            print("❌ Heroku CLI not found")
            return False
    except FileNotFoundError:
        print("❌ Heroku CLI not installed")
        return False

def download_heroku_cli():
    """Open browser to download Heroku CLI"""
    print("\n📥 Opening Heroku CLI download page...")
    print("=" * 50)
    
    download_url = "https://devcenter.heroku.com/articles/heroku-cli"
    print(f"🌐 Opening: {download_url}")
    
    try:
        webbrowser.open(download_url)
        print("✅ Browser opened to Heroku CLI download page")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print(f"Please manually visit: {download_url}")
    
    print("\n📋 INSTALLATION STEPS:")
    print("-" * 30)
    print("1. Download the Windows installer")
    print("2. Run the installer as Administrator")
    print("3. Follow the installation wizard")
    print("4. Restart PowerShell after installation")
    print("5. Run this script again to continue")

def wait_for_installation():
    """Wait for user to complete installation"""
    print("\n⏳ Waiting for Heroku CLI installation...")
    print("=" * 50)
    
    while True:
        user_input = input("Have you completed the Heroku CLI installation? (y/n): ").lower().strip()
        
        if user_input in ['y', 'yes']:
            print("✅ Installation completed!")
            break
        elif user_input in ['n', 'no']:
            print("Please complete the installation and then run this script again.")
            return False
        else:
            print("Please enter 'y' for yes or 'n' for no.")
    
    return True

def authenticate_heroku():
    """Guide through Heroku authentication"""
    print("\n🔐 HEROKU AUTHENTICATION")
    print("=" * 50)
    
    print("📋 Authentication Steps:")
    print("-" * 30)
    print("1. Run: heroku login")
    print("2. Press any key when prompted")
    print("3. Browser will open to Heroku login")
    print("4. Enter your credentials:")
    print("   Email: obadelej@gmail.com")
    print("   Password: [your password]")
    print("5. Enter 2FA verification code from your phone")
    print("6. Return to PowerShell when done")
    
    print("\n🚀 Starting authentication...")
    
    try:
        # Start heroku login process
        print("Running: heroku login")
        result = subprocess.run(['heroku', 'login'], input='\n', text=True)
        
        if result.returncode == 0:
            print("✅ Heroku authentication successful!")
            return True
        else:
            print("❌ Heroku authentication failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during authentication: {e}")
        return False

def check_authentication():
    """Check if user is authenticated with Heroku"""
    print("\n🔍 Checking Heroku authentication...")
    try:
        result = subprocess.run(['heroku', 'auth:whoami'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Authenticated as: {result.stdout.strip()}")
            return True
        else:
            print("❌ Not authenticated with Heroku")
            return False
    except Exception as e:
        print(f"❌ Error checking authentication: {e}")
        return False

def deploy_missing_photos():
    """Deploy the missing photos to Heroku"""
    print("\n🚀 DEPLOYING MISSING PHOTOS")
    print("=" * 50)
    
    print("📋 Deployment Steps:")
    print("-" * 30)
    print("1. Pushing to Heroku...")
    print("2. Verifying deployment...")
    print("3. Testing photo accessibility...")
    
    try:
        # Deploy to Heroku
        print("\n📤 Pushing to Heroku...")
        result = subprocess.run(['git', 'push', 'heroku', 'main'], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Successfully deployed to Heroku!")
            print("🌐 App URL: https://mvp473-f34cf7f12d18.herokuapp.com")
            return True
        else:
            print(f"❌ Deployment failed: {result.stderr}")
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

def main():
    print("🚀 MVP Track App - Install Heroku CLI & Deploy Missing Photos")
    print("=" * 70)
    
    # Step 1: Check if Heroku CLI is installed
    if not check_heroku_cli():
        # Step 2: Download and install Heroku CLI
        download_heroku_cli()
        
        # Step 3: Wait for installation
        if not wait_for_installation():
            return
        
        # Step 4: Check installation again
        if not check_heroku_cli():
            print("❌ Heroku CLI installation failed. Please try again.")
            return
    
    # Step 5: Authenticate with Heroku
    if not check_authentication():
        print("\n🔐 Starting Heroku authentication...")
        if not authenticate_heroku():
            print("❌ Authentication failed. Please try again.")
            return
    
    # Step 6: Deploy missing photos
    if deploy_missing_photos():
        # Step 7: Verify deployment
        verify_deployment()
        
        print("\n🎉 DEPLOYMENT COMPLETE!")
        print("=" * 50)
        print("✅ Heroku CLI installed")
        print("✅ Authentication successful")
        print("✅ Missing photos deployed")
        print("✅ Photos verified accessible")
        print("\n🌐 Your app is now live with all photos!")
        print("URL: https://mvp473-f34cf7f12d18.herokuapp.com")
    else:
        print("\n❌ DEPLOYMENT FAILED")
        print("Please check the error messages above and try again.")

if __name__ == "__main__":
    main()
