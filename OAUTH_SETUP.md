# OAuth 2.0 Setup for 473 MVP Club Registration

This guide will help you set up OAuth 2.0 authentication for sending emails through Gmail API.

## 🔐 Why OAuth 2.0?

Google has deprecated "Less Secure App Access" and now requires OAuth 2.0 for secure email sending. This is more secure and follows modern authentication standards.

## 📋 Prerequisites

- Google Account (the one you want to send emails from)
- Python packages installed (already done):
  - `google-auth`
  - `google-auth-oauthlib`
  - `google-auth-httplib2`

## 🚀 Step-by-Step Setup

### Step 1: Create Google Cloud Project

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create a new project**:
   - Click on the project dropdown at the top
   - Click "New Project"
   - Name: "473 MVP Club Registration"
   - Click "Create"

### Step 2: Enable Gmail API

1. **Go to API Library**: "APIs & Services" → "Library"
2. **Search for "Gmail API"**
3. **Click on "Gmail API"**
4. **Click "Enable"**

### Step 3: Configure OAuth Consent Screen

1. **Go to OAuth consent screen**: "APIs & Services" → "OAuth consent screen"
2. **User Type**: Select "External" (unless you have Google Workspace)
3. **App information**:
   - App name: "473 MVP Club Registration"
   - User support email: your email address
   - App logo: (optional)
4. **Scopes**: Click "Add or Remove Scopes"
   - Search for "Gmail API"
   - Select "https://www.googleapis.com/auth/gmail.send"
5. **Test users**: Add your email address
6. **Save and Continue** through all steps

### Step 4: Create OAuth 2.0 Credentials

1. **Go to Credentials**: "APIs & Services" → "Credentials"
2. **Click "Create Credentials"** → "OAuth 2.0 Client IDs"
3. **Application type**: "Desktop application"
4. **Name**: "473 MVP Email Client"
5. **Click "Create"**
6. **Download the JSON file** and save it as `credentials.json` in your project root

### Step 5: Run OAuth Setup

1. **Run the setup script**:
   ```bash
   python setup_oauth.py
   ```

2. **Follow the browser authentication**:
   - A browser window will open
   - Sign in with your Google account
   - Grant permissions to the app
   - You'll be redirected back to the terminal

3. **Verify setup**:
   - The script will create `token.pickle` file
   - This stores your authentication tokens

## 🧪 Testing the Setup

### Test OAuth Setup

```bash
python setup_oauth.py
```

### Test Email Sending

1. **Start your app**:
   ```bash
   python run.py
   ```

2. **Go to club registration**: http://127.0.0.1:5000/club_registration

3. **Submit a test registration**

4. **Check console output** for OAuth status

## 📁 Important Files

- `credentials.json`: OAuth 2.0 client credentials (download from Google Cloud Console)
- `token.pickle`: Authentication tokens (created automatically)
- `app/services/oauth_email_service.py`: OAuth email service
- `setup_oauth.py`: Setup script

## 🔧 Troubleshooting

### "credentials.json not found"
- Make sure you downloaded the OAuth 2.0 client credentials
- Save it as `credentials.json` in your project root

### "OAuth consent screen not configured"
- Complete the OAuth consent screen setup
- Add your email as a test user

### "Gmail API not enabled"
- Enable Gmail API in your Google Cloud project

### "Permission denied"
- Make sure you're signed in with the correct Google account
- Check that your email is added as a test user

### "Invalid client"
- Download fresh credentials from Google Cloud Console
- Make sure you selected "Desktop application" as the application type

## 🔒 Security Notes

- **Never commit `credentials.json` or `token.pickle` to version control**
- **Keep your OAuth tokens secure**
- **The app will automatically refresh tokens when needed**

## 📧 How It Works

1. **First time**: User authenticates through browser
2. **Subsequent times**: App uses stored tokens
3. **Token refresh**: Automatic when tokens expire
4. **Email sending**: Uses Gmail API with OAuth 2.0

## 🎯 Benefits of OAuth 2.0

- ✅ **More secure** than password-based authentication
- ✅ **No need for app passwords**
- ✅ **Automatic token refresh**
- ✅ **Follows Google's security standards**
- ✅ **Works with 2FA enabled accounts**

## 📞 Support

If you encounter issues:

1. Check the console output for specific error messages
2. Verify all steps in the setup process
3. Make sure your Google account has the necessary permissions
4. Check that Gmail API is enabled in your project

## 🚀 Next Steps

After successful OAuth setup:

1. Test the club registration form
2. Verify emails are being sent to `473mvp@gmail.com`
3. Check that PDF attachments are included
4. Deploy to production (Heroku) with the same setup
