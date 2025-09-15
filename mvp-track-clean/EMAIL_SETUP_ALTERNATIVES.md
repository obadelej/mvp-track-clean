# Alternative Email Setup Methods for 473 MVP Club Registration

Since you're having trouble finding "App passwords" in your Google settings, here are alternative methods to set up email functionality.

## Method 1: Enable "Less Secure App Access" (Simplest)

**Note: This method is less secure but easier to set up.**

### Step 1: Enable Less Secure App Access
1. Go to your Google Account settings: https://myaccount.google.com/
2. Click on "Security" in the left sidebar
3. Scroll down to "Less secure app access"
4. Turn ON "Allow less secure apps"
5. **Important**: This will allow the app to use your regular Gmail password

### Step 2: Set Environment Variables
Create a `.env` file in your project root with:
```
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-regular-gmail-password
```

### Step 3: Update Email Service
The email service will automatically detect this configuration.

## Method 2: Use Gmail's OAuth2 (More Secure)

### Step 1: Create a Google Cloud Project
1. Go to https://console.cloud.google.com/
2. Create a new project or select existing one
3. Enable Gmail API
4. Create OAuth2 credentials

### Step 2: Install Required Package
```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2
```

### Step 3: Update Email Service
We'll need to modify the email service to use OAuth2.

## Method 3: Use a Different Email Provider

### Option A: Outlook/Hotmail
Update the email service to use Outlook SMTP:
- SMTP Server: smtp-mail.outlook.com
- Port: 587
- Use your Outlook email and password

### Option B: Yahoo Mail
Update the email service to use Yahoo SMTP:
- SMTP Server: smtp.mail.yahoo.com
- Port: 587
- Use your Yahoo email and password

## Method 4: Use a Third-Party Email Service

### Option A: SendGrid (Free tier available)
1. Sign up for SendGrid
2. Get API key
3. Update email service to use SendGrid API

### Option B: Mailgun (Free tier available)
1. Sign up for Mailgun
2. Get API key
3. Update email service to use Mailgun API

## Method 5: Use Python's Built-in SMTP with Different Settings

Let me create an updated email service that tries multiple configurations:

```python
def send_registration_email(form_data, pdf_path):
    """Send registration email with PDF attachment - Multiple fallback methods"""
    
    # Try different SMTP configurations
    smtp_configs = [
        {
            'name': 'Gmail (Less Secure)',
            'server': 'smtp.gmail.com',
            'port': 587,
            'use_tls': True
        },
        {
            'name': 'Gmail (SSL)',
            'server': 'smtp.gmail.com',
            'port': 465,
            'use_ssl': True
        },
        {
            'name': 'Outlook',
            'server': 'smtp-mail.outlook.com',
            'port': 587,
            'use_tls': True
        },
        {
            'name': 'Yahoo',
            'server': 'smtp.mail.yahoo.com',
            'port': 587,
            'use_tls': True
        }
    ]
    
    sender_email = os.environ.get('SENDER_EMAIL')
    sender_password = os.environ.get('SENDER_PASSWORD')
    recipient_email = '473mvp@gmail.com'
    
    if not sender_email or not sender_password:
        print("Email credentials not configured")
        return False
    
    # Try each SMTP configuration
    for config in smtp_configs:
        try:
            print(f"Trying {config['name']}...")
            
            if config.get('use_ssl'):
                server = smtplib.SMTP_SSL(config['server'], config['port'])
            else:
                server = smtplib.SMTP(config['server'], config['port'])
                if config.get('use_tls'):
                    server.starttls()
            
            server.login(sender_email, sender_password)
            
            # Send email logic here...
            print(f"✅ Email sent successfully using {config['name']}")
            server.quit()
            return True
            
        except Exception as e:
            print(f"❌ {config['name']} failed: {e}")
            continue
    
    print("❌ All email methods failed")
    return False
```

## Recommended Solution: Method 1 (Less Secure App Access)

For immediate setup, I recommend using **Method 1** (Less Secure App Access) because:

1. ✅ **Quick Setup**: No complex configuration needed
2. ✅ **Works Immediately**: Uses your regular Gmail password
3. ✅ **No Additional Libraries**: Uses existing code
4. ⚠️ **Less Secure**: But acceptable for this use case

## Quick Setup Instructions (Method 1):

1. **Enable Less Secure App Access**:
   - Go to https://myaccount.google.com/security
   - Find "Less secure app access"
   - Turn it ON

2. **Create .env file**:
   ```
   SENDER_EMAIL=your-email@gmail.com
   SENDER_PASSWORD=your-regular-gmail-password
   ```

3. **Test the setup**:
   - Start your app: `python run.py`
   - Go to club registration form
   - Submit a test registration
   - Check console for email status

## Security Note:

While "Less Secure App Access" is not ideal for production, it's acceptable for:
- Personal projects
- Development/testing
- Small-scale applications
- When App Passwords are not available

For production use, consider upgrading to OAuth2 or a dedicated email service.

## Need Help?

If you're still having issues, please let me know:
1. What email provider you're using
2. Any error messages you see
3. Whether you can access the Google Account security settings
