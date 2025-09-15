#!/usr/bin/env python3
"""
OAuth 2.0 Setup Script for 473 MVP Club Registration
"""
import os
import sys

def main():
    print("🔐 OAuth 2.0 Setup for 473 MVP Club Registration")
    print("=" * 50)
    
    # Check if credentials.json exists
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json not found!")
        print("\n📋 Step-by-step instructions to get credentials.json:")
        print("\n1️⃣ Create Google Cloud Project:")
        print("   • Go to https://console.cloud.google.com/")
        print("   • Create a new project or select existing")
        print("   • Note the Project ID")
        
        print("\n2️⃣ Enable Gmail API:")
        print("   • Go to 'APIs & Services' → 'Library'")
        print("   • Search for 'Gmail API'")
        print("   • Click on it and press 'Enable'")
        
        print("\n3️⃣ Configure OAuth Consent Screen:")
        print("   • Go to 'APIs & Services' → 'OAuth consent screen'")
        print("   • User Type: 'External' (unless you have Google Workspace)")
        print("   • App name: '473 MVP Club Registration'")
        print("   • User support email: your email")
        print("   • Developer contact information: your email")
        print("   • Save and continue through all steps")
        
        print("\n4️⃣ Create OAuth 2.0 Credentials:")
        print("   • Go to 'APIs & Services' → 'Credentials'")
        print("   • Click 'Create Credentials' → 'OAuth 2.0 Client IDs'")
        print("   • Application type: 'Desktop application'")
        print("   • Name: '473 MVP Email Client'")
        print("   • Click 'Create'")
        
        print("\n5️⃣ Download Credentials:")
        print("   • Click the download button (JSON file)")
        print("   • Save it as 'credentials.json' in your project root")
        print("   • Run this script again")
        
        return False
    
    print("✅ credentials.json found!")
    
    # Try to set up OAuth
    try:
        from app.services.oauth_email_service import setup_oauth_credentials
        success = setup_oauth_credentials()
        
        if success:
            print("\n🎉 OAuth 2.0 setup completed successfully!")
            print("📧 Your app can now send emails using OAuth 2.0")
            print("\n💡 To test:")
            print("   1. Start your app: python run.py")
            print("   2. Go to club registration form")
            print("   3. Submit a test registration")
            print("   4. Check console for OAuth status")
            return True
        else:
            print("\n❌ OAuth 2.0 setup failed")
            return False
            
    except ImportError as e:
        print(f"❌ Error importing OAuth service: {e}")
        print("💡 Make sure you've installed the required packages:")
        print("   pip install google-auth google-auth-oauthlib google-auth-httplib2")
        return False
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False

if __name__ == '__main__':
    main()
