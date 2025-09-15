# Email Setup Guide for 473 MVP Club Registration

This guide will help you set up email functionality for the club registration form so that when someone submits a registration, it automatically sends a PDF copy to 473mvp@gmail.com.

## Prerequisites

1. **Gmail Account**: You need a Gmail account to send emails
2. **App Password**: You'll need to generate an App Password (not your regular password)
3. **Python Environment**: Make sure you have Python installed

## Step-by-Step Setup Instructions

### Step 1: Enable 2-Factor Authentication on Gmail

1. Go to your Google Account settings: https://myaccount.google.com/
2. Click on "Security" in the left sidebar
3. Under "Signing in to Google", click on "2-Step Verification"
4. Follow the steps to enable 2-factor authentication

### Step 2: Generate an App Password

1. Go to your Google Account settings: https://myaccount.google.com/
2. Click on "Security" in the left sidebar
3. Under "Signing in to Google", click on "App passwords"
4. Select "Mail" as the app and "Other" as the device
5. Click "Generate"
6. **Copy the 16-character password** (it will look like: xxxx xxxx xxxx xxxx)
7. **Save this password securely** - you won't be able to see it again

### Step 3: Set Environment Variables

#### Option A: Using a .env file (Recommended for local development)

1. Create a file named `.env` in your project root directory (same level as `app.py`)
2. Add the following content to the `.env` file:

```
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-16-character-app-password
```

**Replace:**
- `your-email@gmail.com` with your actual Gmail address
- `your-16-character-app-password` with the App Password you generated in Step 2

#### Option B: Set Environment Variables in Windows PowerShell

Open PowerShell and run these commands:

```powershell
$env:SENDER_EMAIL="your-email@gmail.com"
$env:SENDER_PASSWORD="your-16-character-app-password"
```

#### Option C: Set Environment Variables in Windows Command Prompt

Open Command Prompt and run these commands:

```cmd
set SENDER_EMAIL=your-email@gmail.com
set SENDER_PASSWORD=your-16-character-app-password
```

### Step 4: Test the Email Functionality

1. Start your Flask application:
   ```bash
   python run.py
   ```

2. Go to the club registration page: http://127.0.0.1:5000/club_registration

3. Fill out the registration form with test data

4. Click "Submit Registration"

5. Check the console output for email status messages

6. Check the 473mvp@gmail.com inbox for the registration email

### Step 5: Verify Email Configuration

The application will show different messages based on the email configuration:

- **Success**: "Registration submitted successfully! You will receive a confirmation email shortly."
- **Warning**: "Registration submitted successfully! The form has been saved locally. Email notification requires configuration."
- **Error**: "Error submitting registration: [error details]"

## Troubleshooting

### Common Issues and Solutions

#### 1. "Email credentials not configured" message
- **Cause**: Environment variables are not set
- **Solution**: Make sure you've set SENDER_EMAIL and SENDER_PASSWORD environment variables

#### 2. "Authentication failed" error
- **Cause**: Wrong password or email
- **Solution**: 
  - Double-check your Gmail address
  - Make sure you're using the App Password (16 characters), not your regular password
  - Regenerate the App Password if needed

#### 3. "SMTP server connection failed" error
- **Cause**: Network issues or firewall blocking
- **Solution**: 
  - Check your internet connection
  - Make sure port 587 is not blocked by your firewall
  - Try using a different network

#### 4. "Less secure app access" error
- **Cause**: Gmail security settings
- **Solution**: 
  - Make sure you're using an App Password, not your regular password
  - Enable 2-factor authentication if not already enabled

### Testing Email Without Sending

If you want to test the functionality without actually sending emails:

1. Set a dummy password in your environment variables:
   ```
   SENDER_PASSWORD=test-password
   ```

2. The application will detect this and save the registration locally without sending emails

### Security Notes

1. **Never commit your .env file to version control**
2. **Keep your App Password secure**
3. **Use environment variables, not hardcoded credentials**
4. **Regularly rotate your App Password**

## Email Format

When a registration is submitted, the email will include:

- **Subject**: "New Club Registration - [Name] [Surname]"
- **Body**: Summary of the registration details
- **Attachment**: Complete PDF of the filled registration form

## Production Deployment

For production deployment (Heroku), set the environment variables in your hosting platform:

1. Go to your Heroku dashboard
2. Navigate to your app's settings
3. Add the following Config Vars:
   - `SENDER_EMAIL`: your-email@gmail.com
   - `SENDER_PASSWORD`: your-16-character-app-password

## Support

If you encounter any issues:

1. Check the console output for error messages
2. Verify your environment variables are set correctly
3. Test with a simple email client first
4. Check Gmail's security settings

## Files Modified

The following files handle email functionality:

- `app/services/email_service.py` - Email sending logic
- `app/services/pdf_service.py` - PDF generation
- `app/routes/public.py` - Club registration route
- `requirements.txt` - Dependencies (no additional libraries needed)

The email functionality uses Python's built-in `smtplib` library, so no additional packages are required.
