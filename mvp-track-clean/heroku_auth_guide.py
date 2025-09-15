#!/usr/bin/env python3
"""
Heroku Authentication Guide
Provides step-by-step instructions for authenticating with Heroku using 2FA
"""

import subprocess
import time

def check_heroku_cli():
    """Check if Heroku CLI is installed"""
    print("🔍 Checking Heroku CLI installation...")
    try:
        result = subprocess.run(['heroku', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Heroku CLI found: {result.stdout.strip()}")
            return True
        else:
            print("❌ Heroku CLI not found")
            return False
    except FileNotFoundError:
        print("❌ Heroku CLI not installed")
        return False

def install_heroku_cli_instructions():
    """Provide instructions for installing Heroku CLI"""
    print("\n📥 HEROKU CLI INSTALLATION")
    print("=" * 50)
    print("1. Download Heroku CLI from:")
    print("   https://devcenter.heroku.com/articles/heroku-cli")
    print("2. Run the installer")
    print("3. Restart your terminal/PowerShell")
    print("4. Verify installation: heroku --version")

def heroku_login_process():
    """Guide through the Heroku login process"""
    print("\n🔐 HEROKU LOGIN PROCESS")
    print("=" * 50)
    print("Follow these steps to authenticate with Heroku:")
    print()
    print("1. Open PowerShell/Command Prompt")
    print("2. Run: heroku login")
    print("3. Press any key when prompted")
    print("4. Your browser will open to Heroku login page")
    print("5. Enter your credentials:")
    print("   Email: obadelej@gmail.com")
    print("   Password: [your password]")
    print("6. When prompted for 2FA verification code:")
    print("   - Check your phone for the verification code")
    print("   - Enter the 6-digit code")
    print("7. Once authenticated, return to PowerShell")
    print("8. Run: git push heroku main")

def alternative_auth_methods():
    """Provide alternative authentication methods"""
    print("\n🔄 ALTERNATIVE AUTHENTICATION METHODS")
    print("=" * 50)
    
    print("\n📋 Method 1: Heroku API Key (Recommended)")
    print("-" * 40)
    print("1. Go to: https://dashboard.heroku.com/account")
    print("2. Scroll down to 'API Key' section")
    print("3. Click 'Reveal' to show your API key")
    print("4. Copy the API key")
    print("5. Use it for git push:")
    print("   git push https://obadelej@gmail.com:YOUR_API_KEY@git.heroku.com/mvp473-f34cf7f12d18.git main")
    
    print("\n📋 Method 2: Heroku Dashboard Deployment")
    print("-" * 40)
    print("1. Go to: https://dashboard.heroku.com")
    print("2. Find your app: mvp473-f34cf7f12d18")
    print("3. Go to 'Deploy' tab")
    print("4. Connect GitHub repository")
    print("5. Enable automatic deploys")
    print("6. Click 'Deploy Branch' for main branch")
    
    print("\n📋 Method 3: Heroku CLI with API Key")
    print("-" * 40)
    print("1. Set your API key as environment variable:")
    print("   $env:HEROKU_API_KEY='YOUR_API_KEY'")
    print("2. Login using API key:")
    print("   heroku auth:token")
    print("3. Deploy:")
    print("   git push heroku main")

def create_deployment_script():
    """Create a deployment script for after authentication"""
    script_content = '''#!/usr/bin/env python3
"""
Deploy Missing Photos to Heroku
Run this after successful Heroku authentication
"""

import subprocess
import sys

def deploy_to_heroku():
    """Deploy the missing photos to Heroku"""
    print("🚀 Deploying missing photos to Heroku...")
    
    try:
        # Check if we're authenticated
        result = subprocess.run(['heroku', 'auth:whoami'], capture_output=True, text=True)
        if result.returncode != 0:
            print("❌ Not authenticated with Heroku")
            print("Please run 'heroku login' first")
            return False
        
        print(f"✅ Authenticated as: {result.stdout.strip()}")
        
        # Deploy to Heroku
        print("📤 Pushing to Heroku...")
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
    print("\\n🔍 Verifying deployment...")
    
    test_urls = [
        "https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/kirani_competes_on_sunday_in_tokyo_2025-09-13.jpg",
        "https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/kirani_qualifies_for_semi-finals_2025-09-14.jpg",
        "https://mvp473-f34cf7f12d18.herokuapp.com/static/news_photos/world_athletics_championships_starts_on_saturday_2025-09-10.jpg"
    ]
    
    accessible_count = 0
    for url in test_urls:
        try:
            result = subprocess.run(['curl', '-I', '-s', url], capture_output=True, text=True, timeout=10)
            if '200 OK' in result.stdout:
                print(f"  ✅ {url.split('/')[-1]}")
                accessible_count += 1
            else:
                print(f"  ❌ {url.split('/')[-1]}")
        except:
            print(f"  ❌ {url.split('/')[-1]}")
    
    print(f"\\n📊 Verification Results: {accessible_count}/{len(test_urls)} photos accessible")
    
    if accessible_count == len(test_urls):
        print("🎉 ALL MISSING PHOTOS NOW ACCESSIBLE!")
        print("The photo management system should now show 0 missing photos.")
    else:
        print("⚠️  Some photos may not be accessible yet.")

if __name__ == "__main__":
    print("📸 MVP Track App - Deploy Missing Photos")
    print("=" * 50)
    
    if deploy_to_heroku():
        verify_deployment()
    else:
        print("\\n❌ Deployment failed. Please check your Heroku authentication.")
        sys.exit(1)
'''
    
    with open('deploy_after_auth.py', 'w') as f:
        f.write(script_content)
    
    print(f"\n💾 Created deployment script: deploy_after_auth.py")
    print("Run this script after successful Heroku authentication")

def main():
    print("🔐 Heroku Authentication Guide")
    print("=" * 50)
    
    # Check Heroku CLI
    if not check_heroku_cli():
        install_heroku_cli_instructions()
        return
    
    # Guide through login process
    heroku_login_process()
    
    # Provide alternative methods
    alternative_auth_methods()
    
    # Create deployment script
    create_deployment_script()
    
    print("\n💡 RECOMMENDED APPROACH")
    print("=" * 50)
    print("1. Use Method 1 (API Key) - most reliable")
    print("2. Or use Method 2 (Dashboard) - easiest")
    print("3. After authentication, run: python deploy_after_auth.py")
    
    print("\n⚠️  SECURITY NOTE")
    print("=" * 50)
    print("Never share your Heroku password or API key.")
    print("The API key method is more secure than using passwords.")

if __name__ == "__main__":
    main()
