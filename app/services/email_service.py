import smtplib
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders

# Try to import OAuth service
try:
    from app.services.oauth_email_service import send_registration_email_oauth
    OAUTH_AVAILABLE = True
except ImportError:
    OAUTH_AVAILABLE = False

def send_registration_email(form_data, pdf_path):
    """Send registration email with PDF attachment"""
    
    # First, try OAuth 2.0 if available
    if OAUTH_AVAILABLE:
        print("🔐 Attempting OAuth 2.0 authentication...")
        try:
            result = send_registration_email_oauth(form_data, pdf_path)
            if result:
                return True
            else:
                print("⚠️ OAuth 2.0 failed, falling back to SMTP...")
        except Exception as e:
            print(f"⚠️ OAuth 2.0 error: {e}, falling back to SMTP...")
    
    # Fallback to SMTP
    print("📧 Using SMTP fallback...")
    sender_email = os.environ.get('SENDER_EMAIL', 'noreply@473mvp.com')
    sender_password = os.environ.get('SENDER_PASSWORD', '')
    recipient_email = '473mvp@gmail.com'
    
    # Check if email credentials are configured
    if not sender_email or sender_email == 'noreply@473mvp.com':
        print("Email configuration: SENDER_EMAIL not set")
        return False
        
    if not sender_password:
        print("Email configuration: SENDER_PASSWORD not set")
        return False
    
    # Create message
    msg = MIMEMultipart()
    msg['From'] = sender_email
    msg['To'] = recipient_email
    msg['Subject'] = f"New Club Registration - {form_data['name']} {form_data['surname']}"
    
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
    
    msg.attach(MIMEText(body, 'plain'))
    
    # Attach PDF
    if os.path.exists(pdf_path):
        with open(pdf_path, "rb") as attachment:
            part = MIMEBase('application', 'octet-stream')
            part.set_payload(attachment.read())
        
        encoders.encode_base64(part)
        part.add_header(
            'Content-Disposition',
            f'attachment; filename= {os.path.basename(pdf_path)}'
        )
        msg.attach(part)
    
    # Try different SMTP configurations
    smtp_configs = [
        {
            'name': 'Gmail (TLS)',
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
    
    # Try each SMTP configuration
    for config in smtp_configs:
        try:
            print(f"🔧 Trying {config['name']}...")
            
            if config.get('use_ssl'):
                server = smtplib.SMTP_SSL(config['server'], config['port'])
            else:
                server = smtplib.SMTP(config['server'], config['port'])
                if config.get('use_tls'):
                    server.starttls()
            
            server.login(sender_email, sender_password)
            
            # Send the email
            text = msg.as_string()
            server.sendmail(sender_email, recipient_email, text)
            server.quit()
            
            print(f"✅ Registration email sent successfully using {config['name']}")
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            print(f"❌ {config['name']} authentication failed: {e}")
            continue
        except smtplib.SMTPException as e:
            print(f"❌ {config['name']} SMTP error: {e}")
            continue
        except Exception as e:
            print(f"❌ {config['name']} failed: {e}")
            continue
    
    print("❌ All email methods failed")
    print("💡 Try enabling 'Less Secure App Access' in your Google Account settings")
    print("💡 Or use a different email provider (Outlook, Yahoo, etc.)")
    return False
