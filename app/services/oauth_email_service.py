#!/usr/bin/env python3
"""
OAuth 2.0 Email Service for Gmail
"""
import os
import base64
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def get_gmail_service():
    """Get authenticated Gmail service using OAuth 2.0"""
    creds = None
    
    # The file token.pickle stores the user's access and refresh tokens
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If there are no (valid) credentials available, let the user log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Check if credentials.json exists
            if not os.path.exists('credentials.json'):
                print("❌ credentials.json not found!")
                print("💡 Please download OAuth 2.0 credentials from Google Cloud Console")
                print("💡 Save it as 'credentials.json' in your project root")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save the credentials for the next run
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    try:
        # Build the Gmail service
        service = build('gmail', 'v1', credentials=creds)
        return service
    except Exception as e:
        print(f"❌ Error building Gmail service: {e}")
        return None

def send_registration_email_oauth(form_data, pdf_path):
    """Send registration email with PDF attachment using Gmail API OAuth 2.0"""
    
    print("🔐 Using OAuth 2.0 for Gmail authentication...")
    
    # Get Gmail service
    service = get_gmail_service()
    if not service:
        print("❌ Failed to get Gmail service")
        return False
    
    try:
        # Create message
        message = MIMEMultipart()
        message['to'] = '473mvp@gmail.com'
        message['subject'] = f"New Club Registration - {form_data['name']} {form_data['surname']}"
        
        # Email body
        body = f"""
        New Club Registration Received
        
        Member: {form_data['name']} {form_data['surname']}
        Date of Birth: {form_data['dob']}
        Gender: {form_data['gender']}
        Phone: {form_data['phone']}
        Email: {form_data['email']}
        
        Mother/Guardian: {form_data['mother']}
        Mother Phone: {form_data['mother_phone']}
        Mother Email: {form_data['mother_email']}
        
        Father/Guardian: {form_data['father']}
        Father Phone: {form_data['father_phone']}
        Father Email: {form_data['father_email']}
        
        School: {form_data['school']}
        Grade: {form_data['grade']}
        
        Registration Date: {form_data['registration_date']}
        
        Please find the complete membership form attached.
        """
        
        message.attach(MIMEText(body, 'plain'))
        
        # Attach PDF if it exists
        if os.path.exists(pdf_path):
            with open(pdf_path, "rb") as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(attachment.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {os.path.basename(pdf_path)}'
            )
            message.attach(part)
        
        # Encode the message
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
        
        # Send the email
        sent_message = service.users().messages().send(
            userId='me', 
            body={'raw': raw_message}
        ).execute()
        
        print(f"✅ Registration email sent successfully using OAuth 2.0!")
        print(f"📧 Message ID: {sent_message['id']}")
        return True
        
    except HttpError as error:
        print(f"❌ Gmail API error: {error}")
        return False
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False

def setup_oauth_credentials():
    """Helper function to set up OAuth credentials"""
    print("🔧 Setting up OAuth 2.0 credentials...")
    
    if not os.path.exists('credentials.json'):
        print("❌ credentials.json not found!")
        print("\n📋 To get credentials.json:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Go to 'APIs & Services' → 'Credentials'")
        print("5. Click 'Create Credentials' → 'OAuth 2.0 Client IDs'")
        print("6. Application type: 'Desktop application'")
        print("7. Download the JSON file and save as 'credentials.json'")
        return False
    
    # This will trigger the OAuth flow and create token.pickle
    service = get_gmail_service()
    if service:
        print("✅ OAuth 2.0 setup completed successfully!")
        print("💾 Credentials saved to token.pickle")
        return True
    else:
        print("❌ OAuth 2.0 setup failed")
        return False
