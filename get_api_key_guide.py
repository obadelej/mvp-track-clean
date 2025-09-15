#!/usr/bin/env python3
"""
Get Heroku API Key Guide
Helps you get the correct API key for deployment
"""

import webbrowser

def main():
    print("🔑 HEROKU API KEY GUIDE")
    print("=" * 50)
    
    print("⚠️  IMPORTANT: API Key is DIFFERENT from your password!")
    print()
    print("📋 Your credentials:")
    print("  Email: obadelej@gmail.com")
    print("  Password: [your password] (for login only)")
    print("  API Key: [different from password] (for deployment)")
    print()
    
    print("🔍 HOW TO GET YOUR API KEY:")
    print("-" * 30)
    print("1. Go to: https://dashboard.heroku.com/account")
    print("2. Login with your email and password")
    print("3. Enter 2FA code from your phone")
    print("4. Scroll down to find 'API Key' section")
    print("5. Click 'Reveal' button to show the API key")
    print("6. Copy the API key (it's a long string of characters)")
    print()
    
    print("🔑 API KEY vs PASSWORD:")
    print("-" * 30)
    print("Password: Used for logging into Heroku dashboard")
    print("API Key: Used for programmatic access (deployment)")
    print("They are completely different!")
    print()
    
    print("🌐 Opening Heroku account page...")
    try:
        webbrowser.open("https://dashboard.heroku.com/account")
        print("✅ Browser opened to Heroku account page")
    except Exception as e:
        print(f"❌ Could not open browser: {e}")
        print("Please manually visit: https://dashboard.heroku.com/account")
    
    print()
    print("📝 After getting your API key, run:")
    print("   python deploy_with_api_key.py")
    print()
    print("💡 The API key should look something like:")
    print("   a1b2c3d4-e5f6-7890-abcd-ef1234567890")
    print("   (but much longer and with different characters)")

if __name__ == "__main__":
    main()
