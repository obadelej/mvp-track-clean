from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session, send_file
from werkzeug.utils import secure_filename
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import pandas as pd
from datetime import datetime, timezone
import psycopg2
from psycopg2.extras import RealDictCursor
from config import config
import re
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from io import BytesIO


# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Load email environment variables from email.env file
try:
    from dotenv import load_dotenv
    load_dotenv('email.env')
except ImportError:
    pass

app = Flask(__name__)

# Handle Heroku's DATABASE_URL format
def get_database_url():
    database_url = os.environ.get('DATABASE_URL')
    if database_url and database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    return database_url

# Set configuration based on environment
if os.environ.get('FLASK_ENV') == 'production':
    app.config.from_object(config['production'])
    # Override DATABASE_URL for Heroku
    app.config['SQLALCHEMY_DATABASE_URI'] = get_database_url()
else:
    app.config.from_object(config['default'])

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # admin, athlete, parent, supporter, director, executive
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class Athlete(db.Model):
    __tablename__ = 'athletes'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    birth_date = db.Column(db.Date)
    phone = db.Column(db.String(20))
    email = db.Column(db.String(100))
    address = db.Column('Address', db.String(200))
    gender = db.Column(db.String(1))  # M or F
    image_link = db.Column(db.String(200))  # Store uploaded image path

class Event(db.Model):
    __tablename__ = 'events'
    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(100))
    event_code = db.Column(db.String(10))

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    team_name = db.Column(db.String(100))
    team_code = db.Column(db.String(10))
    team_base = db.Column(db.String(100))

class Meet(db.Model):
    __tablename__ = 'meets'
    id = db.Column(db.Integer, primary_key=True)
    meet_name = db.Column(db.String(200))
    meet_code = db.Column(db.String(20))
    start_date = db.Column(db.Date)
    end_date = db.Column(db.Date)
    facility = db.Column(db.String(100))
    location = db.Column(db.String(100))

class Calendar(db.Model):
    __tablename__ = 'calendar'
    id = db.Column(db.Integer, primary_key=True)
    start_date = db.Column(db.Date)        # Start date as proper DATE type
    end_date = db.Column(db.Date)          # End date as proper DATE type
    activity = db.Column(db.String(200))   # Activity description
    venue = db.Column(db.String(200))      # Venue name
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(50), nullable=False)
    low_age = db.Column(db.Integer, nullable=False)
    high_age = db.Column(db.Integer, nullable=False)

class Performance(db.Model):
    __tablename__ = 'performances'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    meet_id = db.Column(db.Integer, db.ForeignKey('meets.id'))
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'))
    mark = db.Column(db.Float)
    wind = db.Column(db.Float)
    date_done = db.Column(db.Date)
    
    # Relationships
    athlete = db.relationship('Athlete', backref='performances')
    event = db.relationship('Event', backref='performances')
    meet = db.relationship('Meet', backref='performances')
    team = db.relationship('Team', backref='performances')

class AthleteEvent(db.Model):
    __tablename__ = 'athlete_events'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))

class AthleteBio(db.Model):
    __tablename__ = 'athlete_bio'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    bio = db.Column(db.Text)

class AthletePB(db.Model):
    __tablename__ = 'athlete_pbs'
    id = db.Column(db.Integer, primary_key=True)
    athlete_id = db.Column(db.Integer, db.ForeignKey('athletes.id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'))
    pb = db.Column(db.Float)

class Coach(db.Model):
    __tablename__ = 'coaches'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10))
    bio = db.Column(db.Text)
    image_link = db.Column(db.String(200))
    role = db.Column(db.String(100))
    area = db.Column(db.String(200))

class Management(db.Model):
    __tablename__ = 'management'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # director, executive
    position = db.Column(db.String(100), nullable=False)  # e.g., "Club President", "Vice President"
    bio = db.Column(db.Text)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))
    image_link = db.Column(db.String(200))
    joined_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))



@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def is_admin_role(role):
    """Check if a role has administrative privileges"""
    admin_roles = ['admin', 'director', 'executive']
    return role in admin_roles

def generate_filled_registration_pdf(form_data):
    """Generate a PDF that looks exactly like the HTML form"""
    import os
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    
    # Create output PDF file path
    pdf_filename = f"{form_data['name']}_{form_data['surname']}_registration.pdf"
    pdf_path = os.path.join(app.static_folder, 'registrations', pdf_filename)
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(pdf_path), exist_ok=True)
    
    try:
        print(f"DEBUG: Starting PDF generation for {pdf_filename}")
        print(f"DEBUG: Output PDF path: {pdf_path}")
        
        # Create the PDF document
        doc = SimpleDocTemplate(pdf_path, pagesize=A4)
        story = []
        
        # Get styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=20,
            alignment=1  # Center alignment
        )
        section_style = ParagraphStyle(
            'SectionTitle',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=10,
            spaceBefore=15
        )
        normal_style = styles['Normal']
        
        # Title
        story.append(Paragraph("473 MVP TRACK AND FIELD CLUB", title_style))
        story.append(Paragraph("MEMBERSHIP FORM", title_style))
        story.append(Spacer(1, 20))
        
        # Personal Information Section
        story.append(Paragraph("PERSONAL INFORMATION", section_style))
        
        personal_data = [
            [Paragraph('Name:', normal_style), Paragraph(form_data.get('name', ''), normal_style)],
            [Paragraph('Surname:', normal_style), Paragraph(form_data.get('surname', ''), normal_style)],
            [Paragraph('Gender:', normal_style), Paragraph(form_data.get('gender', ''), normal_style)],
            [Paragraph('Date of Birth:', normal_style), Paragraph(form_data.get('dob', ''), normal_style)],
            [Paragraph('Address:', normal_style), Paragraph(form_data.get('address', ''), normal_style)],
            [Paragraph('Phone:', normal_style), Paragraph(form_data.get('phone', ''), normal_style)],
            [Paragraph('Email:', normal_style), Paragraph(form_data.get('email', ''), normal_style)],
            [Paragraph('Age:', normal_style), Paragraph(form_data.get('age', ''), normal_style)],
            [Paragraph('Medical Conditions:', normal_style), Paragraph(form_data.get('medical', ''), normal_style)],
            [Paragraph('Height:', normal_style), Paragraph(form_data.get('height', ''), normal_style)],
            [Paragraph('Weight:', normal_style), Paragraph(form_data.get('weight', ''), normal_style)],
            [Paragraph('COVID-19 Vaccination:', normal_style), Paragraph(form_data.get('covid_vaccination', ''), normal_style)],
            [Paragraph('Doctor\'s Clearance:', normal_style), Paragraph(form_data.get('doctors_clearance', ''), normal_style)],
            [Paragraph('School:', normal_style), Paragraph(form_data.get('school', ''), normal_style)],
            [Paragraph('Grade:', normal_style), Paragraph(form_data.get('grade', ''), normal_style)]
        ]
        
        personal_table = Table(personal_data, colWidths=[2*inch, 4*inch])
        personal_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(personal_table)
        story.append(Spacer(1, 15))
        
        # Parent/Guardian Information Section
        story.append(Paragraph("PARENT/GUARDIAN INFORMATION", section_style))
        
        parent_data = [
            [Paragraph('Mother/Guardian:', normal_style), Paragraph(form_data.get('mother', ''), normal_style)],
            [Paragraph('Mother Address:', normal_style), Paragraph(form_data.get('mother_address', ''), normal_style)],
            [Paragraph('Mother Phone:', normal_style), Paragraph(form_data.get('mother_phone', ''), normal_style)],
            [Paragraph('Mother Email:', normal_style), Paragraph(form_data.get('mother_email', ''), normal_style)],
            [Paragraph('Father/Guardian:', normal_style), Paragraph(form_data.get('father', ''), normal_style)],
            [Paragraph('Father Address:', normal_style), Paragraph(form_data.get('father_address', ''), normal_style)],
            [Paragraph('Father Phone:', normal_style), Paragraph(form_data.get('father_phone', ''), normal_style)],
            [Paragraph('Father Email:', normal_style), Paragraph(form_data.get('father_email', ''), normal_style)]
        ]
        
        parent_table = Table(parent_data, colWidths=[2*inch, 4*inch])
        parent_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(parent_table)
        story.append(Spacer(1, 15))
        
        # Events Information Section
        story.append(Paragraph("EVENTS INFORMATION", section_style))
        
        events_data = [
            [Paragraph('Event', normal_style), Paragraph('Personal Best', normal_style), Paragraph('Date', normal_style), Paragraph('Meet', normal_style)],
            [Paragraph(form_data.get('event1', ''), normal_style), Paragraph(form_data.get('pb1', ''), normal_style), Paragraph(form_data.get('date1', ''), normal_style), Paragraph(form_data.get('meet1', ''), normal_style)],
            [Paragraph(form_data.get('event2', ''), normal_style), Paragraph(form_data.get('pb2', ''), normal_style), Paragraph(form_data.get('date2', ''), normal_style), Paragraph(form_data.get('meet2', ''), normal_style)],
            [Paragraph(form_data.get('event3', ''), normal_style), Paragraph(form_data.get('pb3', ''), normal_style), Paragraph(form_data.get('date3', ''), normal_style), Paragraph(form_data.get('meet3', ''), normal_style)],
            [Paragraph(form_data.get('event4', ''), normal_style), Paragraph(form_data.get('pb4', ''), normal_style), Paragraph(form_data.get('date4', ''), normal_style), Paragraph(form_data.get('meet4', ''), normal_style)],
            [Paragraph(form_data.get('event5', ''), normal_style), Paragraph(form_data.get('pb5', ''), normal_style), Paragraph(form_data.get('date5', ''), normal_style), Paragraph(form_data.get('meet5', ''), normal_style)]
        ]
        
        events_table = Table(events_data, colWidths=[1.5*inch, 1.5*inch, 1.5*inch, 1.5*inch])
        events_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey)
        ]))
        story.append(events_table)
        story.append(Spacer(1, 15))
        
        # Signatures Section
        story.append(Paragraph("SIGNATURES OF APPROVAL", section_style))
        
        signatures_data = [
            [Paragraph('Parent/Guardian:', normal_style), Paragraph(form_data.get('parent_signature', ''), normal_style), Paragraph('Date:', normal_style), Paragraph(form_data.get('parent_date', ''), normal_style)]
        ]
        
        signatures_table = Table(signatures_data, colWidths=[2*inch, 2*inch, 1*inch, 1*inch])
        signatures_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
            ('FONTNAME', (3, 0), (3, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(signatures_table)
        
        # Build the PDF
        doc.build(story)
        
        print(f"DEBUG: Successfully created PDF: {pdf_path}")
        print(f"DEBUG: File size: {os.path.getsize(pdf_path)} bytes")
        
        return pdf_path
        
    except Exception as e:
        print(f"ERROR generating PDF: {e}")
        print(f"ERROR type: {type(e).__name__}")
        import traceback
        print(f"ERROR traceback: {traceback.format_exc()}")
        
        # Fallback to creating a simple text file if PDF generation fails
        fallback_path = os.path.join(app.static_folder, 'registrations', f"{form_data['name']}_{form_data['surname']}_registration.txt")
        print(f"DEBUG: Creating fallback text file: {fallback_path}")
        with open(fallback_path, 'w') as f:
            f.write("473 MVP Track and Field Club - Membership Form\n")
            f.write("=" * 50 + "\n\n")
            for key, value in form_data.items():
                f.write(f"{key}: {value}\n")
        return fallback_path

def send_registration_email(form_data, pdf_path):
    """Send registration email with PDF attachment"""
    import smtplib
    from email.mime.multipart import MIMEMultipart
    from email.mime.text import MIMEText
    from email.mime.base import MIMEBase
    from email import encoders
    import os
    
    # Email configuration
    sender_email = os.environ.get('SENDER_EMAIL', 'noreply@473mvp.com')
    sender_password = os.environ.get('SENDER_PASSWORD', '')
    recipient_email = '473mvp@gmail.com'
    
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
    
    # Send email (if credentials are configured)
    if sender_password and sender_password != 'your-app-password':
        try:
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(sender_email, sender_password)
            text = msg.as_string()
            server.sendmail(sender_email, recipient_email, text)
            server.quit()
            print(f"Registration email sent successfully to {recipient_email}")
        except Exception as e:
            print(f"Email sending failed: {e}")
            print("Registration saved locally. Please check email configuration.")
    else:
        print("Email credentials not configured. Registration saved locally.")
        print("To enable email sending, set SENDER_EMAIL and SENDER_PASSWORD environment variables.")
        print("For Gmail, use an App Password (not your regular password).")

# Routes
@app.route('/')
def index():
    # Get counts from database
    athletes_count = Athlete.query.count()
    events_count = Event.query.count()
    meets_count = Meet.query.count()
    performances_count = Performance.query.count()
    
    # Get recent athletes (limit to 5)
    recent_athletes = Athlete.query.order_by(Athlete.id.desc()).limit(5).all()
    

    
    # Process athlete photos for recent athletes - use same logic as athletes page
    for athlete in recent_athletes:
        # First check if athlete has an uploaded image
        if athlete.image_link:
            photo_path = athlete.image_link
        else:
            # Create a mapping for specific athlete names to their actual image files
            athlete_photo_mapping = {
                'gabrielle_hobson': 'gabrielle_hobson.jpg',
                'jaden_emmons': 'jaden_emmons.png',
                'keyon_andrew': 'keyon_andrew.jpg',
                'nelson_wilson-louison': 'nelson_wilson-louison.png',
                'esme_wilson-louison': 'esme_wilson-louison.png',
                'tayvia_modeste': 'tayvia_modeste.png',
                'deniah_modeste': 'deniah_modeste.png',
                'zaiden_james': 'zaiden_james.jpg',
                'krisley_thompson': 'krisley_thompson.jpg',
                'aaron_alexander': 'aaron_alexander.jpg',
                'safiyah_ross': 'safiyah_ross.jpg',
                'shermaurie_thomas': 'shermaurie_thomas.jpg',
                'tayonna_mathlin': 'tayonna_mathlin.jpg',
                'christojen_henry': 'christojen_henry.jpg',
                'dayna_noel': 'dayna_noel.jpg',
                'caylan_st. louis': 'caylan_st. louis.jpg',
                'jaelyne_antoine': 'Jaelyne_antoine.jpg',
                'sapphire_thomas': 'sapphire_thomas.jpg',
                'damarion_gabriel': 'damarion_gabriel.jpg',
                'ghamari_johnson': 'ghamari_johnson.jpg',
                'derrel_lambert': 'derrel_lambert.jpg',
                'shana': 'shana.png',
                'tanteen': 'Tanteen.jpg',
                'albert': 'albert1.png',
                # New athletes with photos
                'arielle_alexander': 'arielle_alexander.jpg',
                'jahdine_noel': 'jahdine_noel.jpg',
                'nareon_jeremiiah': 'nareon_jeremiiah.jpg',
                'zayla_jeremiah': 'zayla_jeremiah.jpg',
                'tashana_thomas': 'tashana_thomas.jpg'
            }
            
            # Create the key for lookup
            athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
            
            # Try to find the athlete's photo
            if athlete_key in athlete_photo_mapping:
                photo_path = f"athlete_photos/{athlete_photo_mapping[athlete_key]}"
            else:
                # Use gender-based placeholder
                if athlete.gender == 'M':
                    photo_path = "athlete_photos/male_placeholder.png"
                else:
                    photo_path = "athlete_photos/female_placeholder.png"
        
        # Add photo_path to athlete object
        athlete.photo_path = photo_path
        
        # Add fallback photo path for onerror
        if athlete.gender == 'M':
            athlete.fallback_photo = "athlete_photos/male_placeholder.png"
        else:
            athlete.fallback_photo = "athlete_photos/female_placeholder.png"
    
    # Get upcoming calendar events for the next 30 days (limit to 5)
    from datetime import timedelta
    today = datetime.now().date()
    thirty_days_from_now = today + timedelta(days=30)
    upcoming_events = Calendar.query.filter(
        Calendar.start_date >= today,
        Calendar.start_date <= thirty_days_from_now
    ).order_by(Calendar.start_date).limit(5).all()
    
    # Get recent performances (limit to 5)
    recent_performances = Performance.query.order_by(Performance.date_done.desc()).limit(5).all()
    
    return render_template('index.html', 
                         athletes_count=athletes_count,
                         events_count=events_count,
                         meets_count=meets_count,
                         performances_count=performances_count,
                         recent_athletes=recent_athletes,
                         upcoming_events=upcoming_events,
                         recent_performances=recent_performances)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        hashed_password = generate_password_hash(password)
        # All new registrations are athletes by default
        new_user = User(username=username, password=hashed_password, role='athlete')
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully!', 'success')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('index'))
    
    # Get counts for dashboard
    athletes_count = Athlete.query.count()
    teams_count = Team.query.count()
    events_count = Event.query.count()
    meets_count = Meet.query.count()
    
    # Get recent athletes
    recent_athletes = Athlete.query.order_by(Athlete.id.desc()).limit(5).all()
    
    # Get upcoming meets
    upcoming_meets = Meet.query.filter(Meet.start_date >= datetime.now().date()).order_by(Meet.start_date).limit(5).all()
    
    return render_template('dashboard.html', 
                         athletes=athletes_count,
                         teams=teams_count,
                         events=events_count,
                         meets=meets_count,
                         recent_athletes=recent_athletes,
                         upcoming_meets=upcoming_meets)

@app.route('/athletes')
def athletes():
    # Get filter parameters from request
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    gender = request.args.get('gender', '').strip()
    team = request.args.get('team', '').strip()
    age_group = request.args.get('age_group', '').strip()
    sort_by = request.args.get('sort_by', 'name').strip()
    sort_order = request.args.get('sort_order', 'asc').strip()
    
    # Start with base query
    query = Athlete.query
    
    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                Athlete.first_name.ilike(search_term),
                Athlete.last_name.ilike(search_term),
                Athlete.email.ilike(search_term),
                Athlete.phone.ilike(search_term)
            )
        )
    
    if gender:
        query = query.filter(Athlete.gender == gender)
    
    # Note: Team filtering removed as Athlete model doesn't have a team field
    # if team:
    #     query = query.filter(Athlete.team == team)
    
    if age_group:
        # Calculate age based on birth_date
        from datetime import date
        today = date.today()
        if age_group == 'under_12':
            cutoff_date = today.replace(year=today.year - 12)
            query = query.filter(Athlete.birth_date >= cutoff_date)
        elif age_group == '12_14':
            cutoff_date_12 = today.replace(year=today.year - 12)
            cutoff_date_14 = today.replace(year=today.year - 14)
            query = query.filter(
                Athlete.birth_date < cutoff_date_12,
                Athlete.birth_date >= cutoff_date_14
            )
        elif age_group == '15_17':
            cutoff_date_15 = today.replace(year=today.year - 15)
            cutoff_date_17 = today.replace(year=today.year - 17)
            query = query.filter(
                Athlete.birth_date < cutoff_date_15,
                Athlete.birth_date >= cutoff_date_17
            )
        elif age_group == '18_plus':
            cutoff_date = today.replace(year=today.year - 18)
            query = query.filter(Athlete.birth_date < cutoff_date)
    
    # Apply sorting
    if sort_by == 'name':
        if sort_order == 'asc':
            query = query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc())
        else:
            query = query.order_by(Athlete.first_name.desc(), Athlete.last_name.desc())
    elif sort_by == 'gender':
        if sort_order == 'asc':
            query = query.order_by(Athlete.gender.asc(), Athlete.last_name.asc())
        else:
            query = query.order_by(Athlete.gender.desc(), Athlete.last_name.desc())
    elif sort_by == 'birth_date':
        if sort_order == 'asc':
            query = query.order_by(Athlete.birth_date.asc())
        else:
            query = query.order_by(Athlete.birth_date.desc())
    else:  # default sorting
        query = query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc())
    
    # Apply pagination
    pagination = query.paginate(page=page, per_page=12, error_out=False)
    athletes_list = pagination.items
    
    # Note: Team list removed as Athlete model doesn't have a team field
    # teams = db.session.query(Athlete.team).distinct().filter(Athlete.team.isnot(None)).all()
    # team_list = [team[0] for team in teams if team[0]]
    team_list = []
    
    # Process athlete photos - use direct path construction for Heroku
    for athlete in athletes_list:
        # First check if athlete has an uploaded image
        if athlete.image_link:
            photo_path = athlete.image_link
        else:
            # Create a mapping for specific athlete names to their actual image files
            athlete_photo_mapping = {
                'gabrielle_hobson': 'gabrielle_hobson.jpg',
                'jaden_emmons': 'jaden_emmons.png',
                'keyon_andrew': 'keyon_andrew.jpg',
                'nelson_wilson-louison': 'nelson_wilson-louison.png',
                'esme_wilson-louison': 'esme_wilson-louison.png',
                'tayvia_modeste': 'tayvia_modeste.png',
                'deniah_modeste': 'deniah_modeste.png',
                'zaiden_james': 'zaiden_james.jpg',
                'krisley_thompson': 'krisley_thompson.jpg',
                'aaron_alexander': 'aaron_alexander.jpg',
                'safiyah_ross': 'safiyah_ross.jpg',
                'shermaurie_thomas': 'shermaurie_thomas.jpg',
                'tayonna_mathlin': 'tayonna_mathlin.jpg',
                'christojen_henry': 'christojen_henry.jpg',
                'dayna_noel': 'dayna_noel.jpg',
                'caylan_st. louis': 'caylan_st. louis.jpg',
                'jaelyne_antoine': 'Jaelyne_antoine.jpg',
                'sapphire_thomas': 'sapphire_thomas.jpg',
                'damarion_gabriel': 'damarion_gabriel.jpg',
                'ghamari_johnson': 'ghamari_johnson.jpg',
                'derrel_lambert': 'derrel_lambert.jpg',
                'shana': 'shana.png',
                'tanteen': 'Tanteen.jpg',
                'albert': 'albert1.png',
                # New athletes with photos
                'arielle_alexander': 'arielle_alexander.jpg',
                'jahdine_noel': 'jahdine_noel.jpg',
                'nareon_jeremiiah': 'nareon_jeremiiah.jpg',
                'zayla_jeremiah': 'zayla_jeremiah.jpg',
                'tashana_thomas': 'tashana_thomas.jpg'
            }
            
            # Create the key for lookup
            athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
            
            # Try to find the athlete's photo
            if athlete_key in athlete_photo_mapping:
                photo_path = f"athlete_photos/{athlete_photo_mapping[athlete_key]}"
            else:
                # Use gender-based placeholder
                if athlete.gender == 'M':
                    photo_path = "athlete_photos/male_placeholder.png"
                else:
                    photo_path = "athlete_photos/female_placeholder.png"
        
        # Add photo_path to athlete object
        athlete.photo_path = photo_path
        
        # Add fallback photo path for onerror
        if athlete.gender == 'M':
            athlete.fallback_photo = "athlete_photos/male_placeholder.png"
        else:
            athlete.fallback_photo = "athlete_photos/female_placeholder.png"
    
    return render_template('athletes.html', 
                         athletes=athletes_list, 
                         teams=team_list,
                         pagination=pagination,
                         filters={
                             'search': search,
                             'gender': gender,
                             'team': team,
                             'age_group': age_group,
                             'sort_by': sort_by,
                             'sort_order': sort_order
                         })

@app.route('/athlete/<int:athlete_id>')
def athlete_detail(athlete_id):
    athlete = Athlete.query.get_or_404(athlete_id)
    
    # Sort events: numbers only first, then numbers+letters, then letters only
    def event_sort_key(event):
        display_name = event.event_code or event.event_name or ""
        if not display_name:
            return (2, 0, display_name)  # 2 for empty names
        
        # Check if it's numbers only
        if display_name.isdigit():
            return (0, int(display_name), display_name)  # 0 for numbers only
        
        # Check if it starts with a number
        if display_name[0].isdigit():
            # Extract the number part and convert to int for numerical sorting
            import re
            number_match = re.match(r'(\d+)', display_name)
            if number_match:
                return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
        
        return (2, 0, display_name)  # 2 for letters only
    
    # Get all events for dropdowns
    events = sorted(Event.query.all(), key=event_sort_key)
    teams = Team.query.all()
    
    # Get athlete's performances with meet information
    performances = db.session.query(Performance, Meet.meet_name).join(
        Meet, Performance.meet_id == Meet.id
    ).filter(Performance.athlete_id == athlete_id).order_by(Performance.date_done.desc()).all()
    
    # Get unique events from performances and add to athlete_events if not already there
    performance_events = set()
    for performance, _ in performances:
        if performance.event_id:
            performance_events.add(performance.event_id)
    
    # Add events from performances to athlete_events if not already there
    existing_athlete_events = {ae.event_id for ae in AthleteEvent.query.filter_by(athlete_id=athlete_id).all()}
    for event_id in performance_events:
        if event_id not in existing_athlete_events:
            new_athlete_event = AthleteEvent(athlete_id=athlete_id, event_id=event_id)
            db.session.add(new_athlete_event)
    
    # Commit the new athlete events
    db.session.commit()
    
    # Get updated athlete events (now including events from performances)
    athlete_events = AthleteEvent.query.filter_by(athlete_id=athlete_id).all()
    
    # Get athlete bio
    athlete_bio = AthleteBio.query.filter_by(athlete_id=athlete_id).first()
    
    # Get personal bests for each event the athlete participates in
    athlete_pbs = {}
    for athlete_event in athlete_events:
        event_id = athlete_event.event_id
        pb_record = AthletePB.query.filter_by(athlete_id=athlete_id, event_id=event_id).first()
        if pb_record:
            athlete_pbs[event_id] = pb_record.pb
        else:
            # Find the best performance for this event
            best_performance = Performance.query.filter_by(
                athlete_id=athlete_id, 
                event_id=event_id
            ).order_by(Performance.mark.asc()).first()  # Assuming lower is better for track events
            
            if best_performance:
                athlete_pbs[event_id] = best_performance.mark
    
    # Get athlete photo - use direct path construction for Heroku
    # First check if athlete has an uploaded image
    if athlete.image_link:
        photo_path = athlete.image_link
    else:
        # Create a mapping for specific athlete names to their actual image files
        athlete_photo_mapping = {
            'gabrielle_hobson': 'gabrielle_hobson.jpg',
            'jaden_emmons': 'jaden_emmons.png',
            'keyon_andrew': 'keyon_andrew.jpg',
            'nelson_wilson-louison': 'nelson_wilson-louison.png',
            'esme_wilson-louison': 'esme_wilson-louison.png',
            'tayvia_modeste': 'tayvia_modeste.png',
            'deniah_modeste': 'deniah_modeste.png',
            'zaiden_james': 'zaiden_james.jpg',
            'krisley_thompson': 'krisley_thompson.jpg',
            'aaron_alexander': 'aaron_alexander.jpg',
            'safiyah_ross': 'safiyah_ross.jpg',
            'shermaurie_thomas': 'shermaurie_thomas.jpg',
            'tayonna_mathlin': 'tayonna_mathlin.jpg',
            'christojen_henry': 'christojen_henry.jpg',
            'dayna_noel': 'dayna_noel.jpg',
            'caylan_st. louis': 'caylan_st. louis.jpg',
            'jaelyne_antoine': 'Jaelyne_antoine.jpg',
            'sapphire_thomas': 'sapphire_thomas.jpg',
            'damarion_gabriel': 'damarion_gabriel.jpg',
            'ghamari_johnson': 'ghamari_johnson.jpg',
            'derrel_lambert': 'derrel_lambert.jpg',
            'shana': 'shana.png',
            'tanteen': 'Tanteen.jpg',
            'albert': 'albert1.png',
            # New athletes with photos
            'arielle_alexander': 'arielle_alexander.jpg',
            'jahdine_noel': 'jahdine_noel.jpg',
            'nareon_jeremiiah': 'nareon_jeremiiah.jpg',
            'zayla_jeremiah': 'zayla_jeremiah.jpg',
            'tashana_thomas': 'tashana_thomas.jpg'
        }
        
        # Create the key for lookup
        athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
        
        # Try to find the athlete's photo
        if athlete_key in athlete_photo_mapping:
            photo_path = f"athlete_photos/{athlete_photo_mapping[athlete_key]}"
        else:
            # Use gender-based placeholder
            if athlete.gender == 'M':
                photo_path = "athlete_photos/male_placeholder.png"
            else:
                photo_path = "athlete_photos/female_placeholder.png"
    
    return render_template('athlete_detail.html', 
                         athlete=athlete, 
                         events=events, 
                         teams=teams,
                         athlete_events=athlete_events,
                         athlete_bio=athlete_bio,
                         athlete_pbs=athlete_pbs,
                         performances=performances,
                         photo_path=photo_path)

@app.route('/athlete/add', methods=['GET', 'POST'])
@login_required
def add_athlete():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('athletes'))
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        birth_date = request.form['birth_date']
        gender = request.form['gender']
        phone = request.form['phone']
        email = request.form['email']
        address = request.form['address']
        
        new_athlete = Athlete(
            first_name=first_name,
            last_name=last_name,
            birth_date=datetime.strptime(birth_date, '%Y-%m-%d').date() if birth_date else None,
            gender=gender,
            phone=phone,
            email=email,
            address=address
        )
        
        db.session.add(new_athlete)
        db.session.commit()
        
        flash('Athlete added successfully!', 'success')
        return redirect(url_for('athletes'))
    
    return render_template('add_athlete.html')

@app.route('/athlete/edit/<int:athlete_id>', methods=['GET', 'POST'])
@login_required
def edit_athlete(athlete_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('athletes'))
    
    athlete = Athlete.query.get_or_404(athlete_id)
    
    if request.method == 'POST':
        athlete.first_name = request.form['first_name']
        athlete.last_name = request.form['last_name']
        athlete.birth_date = datetime.strptime(request.form['birth_date'], '%Y-%m-%d').date() if request.form['birth_date'] else None
        athlete.gender = request.form['gender']
        athlete.phone = request.form['phone']
        athlete.email = request.form['email']
        athlete.address = request.form['address']
        
        # Handle image upload
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                # Check file type
                allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    # Create filename based on athlete name
                    filename = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
                    filename = secure_filename(filename)
                    filepath = os.path.join(app.static_folder, 'athlete_photos', filename)
                    
                    # Save the file
                    file.save(filepath)
                    
                    # Save the image path to the database
                    athlete.image_link = f"athlete_photos/{filename}"
                    flash(f'Profile image uploaded successfully!', 'success')
                else:
                    flash('Invalid file type. Please upload a PNG, JPG, JPEG, or GIF file.', 'error')
        
        db.session.commit()
        flash('Athlete updated successfully!', 'success')
        return redirect(url_for('athletes'))
    
    # Process athlete photo for display
    # First check if athlete has an uploaded image
    if athlete.image_link:
        photo_path = athlete.image_link
    else:
        # Create a mapping for specific athlete names to their actual image files
        athlete_photo_mapping = {
            'gabrielle_hobson': 'gabrielle_hobson.jpg',
            'jaden_emmons': 'jaden_emmons.png',
            'keyon_andrew': 'keyon_andrew.jpg',
            'nelson_wilson-louison': 'nelson_wilson-louison.png',
            'esme_wilson-louison': 'esme_wilson-louison.png',
            'tayvia_modeste': 'tayvia_modeste.png',
            'deniah_modeste': 'deniah_modeste.png',
            'zaiden_james': 'zaiden_james.jpg',
            'krisley_thompson': 'krisley_thompson.jpg',
            'aaron_alexander': 'aaron_alexander.jpg',
            'safiyah_ross': 'safiyah_ross.jpg',
            'shermaurie_thomas': 'shermaurie_thomas.jpg',
            'tayonna_mathlin': 'tayonna_mathlin.jpg',
            'christojen_henry': 'christojen_henry.jpg',
            'dayna_noel': 'dayna_noel.jpg',
            'caylan_st. louis': 'caylan_st. louis.jpg',
            'jaelyne_antoine': 'Jaelyne_antoine.jpg',
            'sapphire_thomas': 'sapphire_thomas.jpg',
            'damarion_gabriel': 'damarion_gabriel.jpg',
            'ghamari_johnson': 'ghamari_johnson.jpg',
            'derrel_lambert': 'derrel_lambert.jpg',
            'shana': 'shana.png',
            'tanteen': 'Tanteen.jpg',
            'albert': 'albert1.png',
            # New athletes with photos
            'arielle_alexander': 'arielle_alexander.jpg',
            'jahdine_noel': 'jahdine_noel.jpg',
            'nareon_jeremiiah': 'nareon_jeremiiah.jpg',
            'zayla_jeremiah': 'zayla_jeremiah.jpg',
            'tashana_thomas': 'tashana_thomas.jpg'
        }
        
        # Create the key for lookup
        athlete_key = f"{athlete.first_name.lower()}_{athlete.last_name.lower()}"
        
        # Try to find the athlete's photo
        if athlete_key in athlete_photo_mapping:
            photo_path = f"athlete_photos/{athlete_photo_mapping[athlete_key]}"
        else:
            # Use gender-based placeholder
            if athlete.gender == 'M':
                photo_path = "athlete_photos/male_placeholder.png"
            else:
                photo_path = "athlete_photos/female_placeholder.png"
    
    # Add photo_path to athlete object
    athlete.photo_path = photo_path
    
    # Add fallback photo path for onerror
    if athlete.gender == 'M':
        athlete.fallback_photo = "athlete_photos/male_placeholder.png"
    else:
        athlete.fallback_photo = "athlete_photos/female_placeholder.png"
    
    return render_template('edit_athlete.html', athlete=athlete)

@app.route('/athlete/delete/<int:athlete_id>', methods=['POST'])
@login_required
def delete_athlete(athlete_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'}), 403
    
    try:
        athlete = Athlete.query.get_or_404(athlete_id)
        
        # Delete all related records first
        # Delete performances
        Performance.query.filter_by(athlete_id=athlete_id).delete()
        
        # Delete athlete events
        AthleteEvent.query.filter_by(athlete_id=athlete_id).delete()
        
        # Delete athlete bio
        AthleteBio.query.filter_by(athlete_id=athlete_id).delete()
        
        # Delete athlete personal bests
        AthletePB.query.filter_by(athlete_id=athlete_id).delete()
        
        # Now delete the athlete
        db.session.delete(athlete)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Athlete deleted successfully!'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error deleting athlete: {str(e)}'}), 500

@app.route('/import_athletes', methods=['POST'])
@login_required
def import_athletes():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'})
    
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        # Check file extension
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({'success': False, 'error': 'Invalid file type. Please upload an Excel file (.xlsx or .xls)'})
        
        # Read the Excel file
        df = pd.read_excel(file)
        
        # Expected columns (case-insensitive)
        expected_columns = ['first_name', 'last_name', 'birth_date', 'phone', 'email', 'address', 'gender']
        
        # Check if required columns exist
        df_columns = [col.lower().strip() for col in df.columns]
        if 'first_name' not in df_columns or 'last_name' not in df_columns:
            return jsonify({'success': False, 'error': 'Excel file must contain "first_name" and "last_name" columns'})
        
        # Rename columns to match expected format
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            if col_lower in expected_columns:
                column_mapping[col] = col_lower
        
        df = df.rename(columns=column_mapping)
        
        # Initialize counters
        added = 0
        skipped = 0
        errors = 0
        
        # Process each row
        for index, row in df.iterrows():
            try:
                # Get required fields
                first_name = str(row.get('first_name', '')).strip()
                last_name = str(row.get('last_name', '')).strip()
                
                # Skip if first_name or last_name is empty
                if not first_name or not last_name:
                    errors += 1
                    continue
                
                # Check if athlete already exists
                existing_athlete = Athlete.query.filter_by(
                    first_name=first_name,
                    last_name=last_name
                ).first()
                
                if existing_athlete:
                    skipped += 1
                    continue
                
                # Create new athlete
                new_athlete = Athlete(
                    first_name=first_name,
                    last_name=last_name,
                    birth_date=pd.to_datetime(row.get('birth_date')).date() if pd.notna(row.get('birth_date')) else None,
                    phone=str(row.get('phone', '')).strip() if pd.notna(row.get('phone')) else None,
                    email=str(row.get('email', '')).strip() if pd.notna(row.get('email')) else None,
                    address=str(row.get('address', '')).strip() if pd.notna(row.get('address')) else None,
                    gender=str(row.get('gender', '')).strip().upper() if pd.notna(row.get('gender')) else None
                )
                
                # Validate gender
                if new_athlete.gender and new_athlete.gender not in ['M', 'F']:
                    new_athlete.gender = None
                
                db.session.add(new_athlete)
                added += 1
                
            except Exception as e:
                errors += 1
                continue
        
        # Commit all changes
        db.session.commit()
        
        return jsonify({
            'success': True,
            'added': added,
            'skipped': skipped,
            'errors': errors
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error processing file: {str(e)}'})

@app.route('/download_athlete_template')
@login_required
def download_athlete_template():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('athletes'))
    
    try:
        # Create a sample DataFrame
        sample_data = {
            'first_name': ['John', 'Jane', 'Michael'],
            'last_name': ['Doe', 'Smith', 'Johnson'],
            'birth_date': ['2005-03-15', '2006-07-22', '2004-11-08'],
            'phone': ['473-555-0101', '473-555-0102', '473-555-0103'],
            'email': ['john.doe@email.com', 'jane.smith@email.com', 'michael.johnson@email.com'],
            'address': ['123 Main St, St. George', '456 Oak Ave, St. George', '789 Pine Rd, St. George'],
            'gender': ['M', 'F', 'M']
        }
        
        df = pd.DataFrame(sample_data)
        
        # Create Excel file in memory
        from io import BytesIO
        output = BytesIO()
        
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Athletes', index=False)
            
            # Get the workbook and worksheet
            workbook = writer.book
            worksheet = writer.sheets['Athletes']
            
            # Add instructions
            instructions = [
                ['INSTRUCTIONS:'],
                ['1. Fill in the athlete information below the header row'],
                ['2. Required columns: first_name, last_name'],
                ['3. Optional columns: birth_date, phone, email, address, gender'],
                ['4. Gender should be M (Male) or F (Female)'],
                ['5. Birth dates should be in YYYY-MM-DD format'],
                ['6. Save the file and upload it using the "Add Athletes From File" button'],
                [''],
                ['NOTE: Athletes with the same first_name and last_name will be skipped to avoid duplicates']
            ]
            
            for i, instruction in enumerate(instructions):
                worksheet.cell(row=i+1, column=1, value=instruction[0])
            
            # Move the data down
            for row in range(len(df) + 1):
                for col in range(len(df.columns)):
                    cell_value = df.iloc[row-1, col] if row > 0 else df.columns[col]
                    worksheet.cell(row=row+len(instructions)+1, column=col+1, value=cell_value)
        
        output.seek(0)
        
        from flask import send_file
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name='athlete_import_template.xlsx'
        )
        
    except Exception as e:
        flash(f'Error creating template: {str(e)}', 'error')
        return redirect(url_for('athletes'))

@app.route('/import_calendar', methods=['POST'])
@login_required
def import_calendar():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'})
    
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file uploaded'})
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        # Check file extension - only Excel files allowed
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({'success': False, 'error': 'Invalid file type. Please upload an Excel file (.xlsx or .xls)'})
        
        # Clear existing calendar events
        Calendar.query.delete()
        db.session.commit()
        
        # Process Excel file
        df = pd.read_excel(file)
        
        # Expected columns (case-insensitive)
        expected_columns = ['date', 'activity', 'venue']
        
        # Check if required columns exist
        df_columns = [col.lower().strip() for col in df.columns]
        if 'date' not in df_columns:
            return jsonify({'success': False, 'error': 'Excel file must contain "Date" column'})
        
        # Rename columns to match expected format
        column_mapping = {}
        for col in df.columns:
            col_lower = col.lower().strip()
            if col_lower in expected_columns:
                column_mapping[col] = col_lower
        
        df = df.rename(columns=column_mapping)
        
        # Initialize counters
        added = 0
        errors = 0
        
        # Process each row
        for index, row in df.iterrows():
            try:
                # Extract variables from row
                date = str(row.get('date', '')).strip()
                activity = str(row.get('activity', 'Track Meet')).strip()
                venue = str(row.get('venue', 'TBD')).strip()
                
                # Skip if date is empty
                if not date:
                    errors += 1
                    continue
                
                # Enhanced date processing logic
                def parse_date_string(date_str):
                    """Convert date string to Date object with comprehensive format support"""
                    try:
                        if not date_str or not date_str.strip():
                            return None
                        
                        date_str = date_str.strip()
                        
                        # Handle datetime strings (remove time part)
                        if ' ' in date_str:
                            date_str = date_str.split(' ')[0]
                        
                        # Try different date formats
                        formats_to_try = [
                            '%d/%m/%Y',    # DD/MM/YYYY
                            '%d-%m-%Y',    # DD-MM-YYYY
                            '%d.%m.%Y',    # DD.MM.YYYY
                            '%Y-%m-%d',    # YYYY-MM-DD
                            '%m/%d/%Y',    # MM/DD/YYYY
                            '%d/%m/%y',    # DD/MM/YY
                            '%d-%m-%y',    # DD-MM-YY
                            '%Y/%m/%d',    # YYYY/MM/DD
                            '%d.%m.%y',    # DD.MM.YY
                        ]
                        
                        for fmt in formats_to_try:
                            try:
                                return datetime.strptime(date_str, fmt).date()
                            except ValueError:
                                continue
                        
                        # Handle special cases
                        # 1. Handle "15 – 17.8.2025" (en dash)
                        if '–' in date_str:
                            parts = date_str.split('–')
                            if len(parts) == 2:
                                date_part = parts[1].strip()
                                for fmt in formats_to_try:
                                    try:
                                        return datetime.strptime(date_part, fmt).date()
                                    except ValueError:
                                        continue
                        
                        # 2. Handle "28.07 – 02.08.2026" (en dash with full dates)
                        if '–' in date_str and '.' in date_str:
                            parts = date_str.split('–')
                            if len(parts) == 2:
                                # Try the second part (end date)
                                end_part = parts[1].strip()
                                for fmt in formats_to_try:
                                    try:
                                        return datetime.strptime(end_part, fmt).date()
                                    except ValueError:
                                        continue
                        
                        # 3. Handle "13 – 22.9.2025" (en dash with partial start)
                        if '–' in date_str and len(date_str.split('–')) == 2:
                            parts = date_str.split('–')
                            start_part = parts[0].strip()
                            end_part = parts[1].strip()
                            
                            # Try to parse end part first
                            for fmt in formats_to_try:
                                try:
                                    end_date = datetime.strptime(end_part, fmt).date()
                                    # If start part is just a day number, construct full date
                                    if start_part.isdigit() and len(start_part) <= 2:
                                        try:
                                            day = int(start_part)
                                            if 1 <= day <= 31:
                                                return end_date.replace(day=day)
                                        except:
                                            pass
                                    return end_date
                                except ValueError:
                                    continue
                        
                        return None
                    except Exception as e:
                        print(f"Error parsing date '{date_str}': {e}")
                        return None
                
                # Process the date
                start_date_obj = parse_date_string(date)
                end_date_obj = parse_date_string(date)
                
                # If we have a range (contains dash or en dash), try to parse start and end separately
                if ('-' in date or '–' in date) and (len(date.split('-')) == 2 or len(date.split('–')) == 2):
                    # Handle both regular dash and en dash
                    if '–' in date:
                        parts = date.split('–')
                    else:
                        parts = date.split('-')
                    
                    start_part = parts[0].strip()
                    end_part = parts[1].strip()
                    
                    start_date_obj = parse_date_string(start_part)
                    end_date_obj = parse_date_string(end_part)
                    
                    # If start parsing failed, try to construct from end date
                    if not start_date_obj and end_date_obj:
                        # Try to extract day from start_part and combine with end_date
                        try:
                            day = int(start_part)
                            if 1 <= day <= 31:
                                # Use the same month and year as end_date
                                start_date_obj = end_date_obj.replace(day=day)
                        except:
                            pass
                
                # start_date_obj and end_date_obj are already Date objects from the parsing above
                
                # Skip if we couldn't parse the dates
                if not start_date_obj:
                    print(f"Failed to parse date: '{date}' for activity: '{activity}'")
                    errors += 1
                    continue
                
                print(f"Successfully parsed: Activity='{activity}', Start='{start_date_obj}', End='{end_date_obj}', Venue='{venue}'")
                
                # Create new calendar event
                new_calendar_event = Calendar(
                    start_date=start_date_obj,
                    end_date=end_date_obj,
                    activity=activity,
                    venue=venue
                )
                
                db.session.add(new_calendar_event)
                added += 1
                
            except Exception as e:
                errors += 1
                continue
        
        # Commit all changes
        db.session.commit()
        
        return jsonify({
            'success': True,
            'added': added,
            'errors': errors
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error processing file: {str(e)}'})

@app.route('/teams')
@login_required
def teams():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    teams_list = Team.query.all()
    return render_template('teams.html', teams=teams_list)

@app.route('/team/add', methods=['GET', 'POST'])
@login_required
def add_team():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('teams'))
    
    if request.method == 'POST':
        team_name = request.form['team_name']
        team_code = request.form['team_code']
        team_base = request.form['team_base']
        
        new_team = Team(team_name=team_name, team_code=team_code, team_base=team_base)
        db.session.add(new_team)
        db.session.commit()
        
        flash('Team added successfully!', 'success')
        return redirect(url_for('teams'))
    
    return render_template('add_team.html')

@app.route('/team/edit/<int:team_id>', methods=['GET', 'POST'])
@login_required
def edit_team(team_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('teams'))
    
    team = Team.query.get_or_404(team_id)
    
    if request.method == 'POST':
        team.team_name = request.form['team_name']
        team.team_code = request.form['team_code']
        team.team_base = request.form['team_base']
        
        db.session.commit()
        flash('Team updated successfully!', 'success')
        return redirect(url_for('teams'))
    
    return render_template('edit_team.html', team=team)

@app.route('/team/delete/<int:team_id>', methods=['POST'])
@login_required
def delete_team(team_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('teams'))
    
    team = Team.query.get_or_404(team_id)
    db.session.delete(team)
    db.session.commit()
    
    return jsonify({'message': 'Team deleted successfully'})

@app.route('/events')
@login_required
def events():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    # Sort events: numbers only first, then numbers+letters, then letters only
    def event_sort_key(event):
        display_name = event.event_code or event.event_name or ""
        if not display_name:
            return (2, 0, display_name)  # 2 for empty names
        
        # Check if it's numbers only
        if display_name.isdigit():
            return (0, int(display_name), display_name)  # 0 for numbers only
        
        # Check if it starts with a number
        if display_name[0].isdigit():
            # Extract the number part and convert to int for numerical sorting
            import re
            number_match = re.match(r'(\d+)', display_name)
            if number_match:
                return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
        
        return (2, 0, display_name)  # 2 for letters only
    
    events_list = sorted(Event.query.all(), key=event_sort_key)
    return render_template('events.html', events=events_list)

@app.route('/event/add', methods=['GET', 'POST'])
@login_required
def add_event():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('events'))
    
    if request.method == 'POST':
        event_name = request.form['event_name']
        event_code = request.form['event_code']
        
        new_event = Event(event_name=event_name, event_code=event_code)
        db.session.add(new_event)
        db.session.commit()
        
        flash('Event added successfully!', 'success')
        return redirect(url_for('events'))
    
    return render_template('add_event.html')

@app.route('/event/edit/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_event(event_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('events'))
    
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        event.event_name = request.form['event_name']
        event.event_code = request.form['event_code']
        
        db.session.commit()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('events'))
    
    return render_template('edit_event.html', event=event)

@app.route('/event/delete/<int:event_id>', methods=['POST'])
@login_required
def delete_event(event_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('events'))
    
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    
    return jsonify({'message': 'Event deleted successfully'})

@app.route('/calendar')
def calendar():
    # Calendar is viewable by all users, but only admins can edit
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '')
    start_date_filter = request.args.get('start_date', '')
    venue_filter = request.args.get('venue', '')
    per_page = 10  # Number of events per page
    
    # Build query with filters
    query = Calendar.query
    
    if search:
        query = query.filter(Calendar.activity.ilike(f'%{search}%'))
    
    if start_date_filter:
        try:
            # Convert DD/MM/YYYY to YYYY-MM-DD for database comparison
            date_parts = start_date_filter.split('/')
            if len(date_parts) == 3:
                db_date = f"{date_parts[2]}-{date_parts[1]}-{date_parts[0]}"
                query = query.filter(Calendar.start_date == db_date)
        except:
            pass  # Ignore invalid date formats
    
    if venue_filter:
        query = query.filter(Calendar.venue.ilike(f'%{venue_filter}%'))
    
    # Get paginated calendar events sorted by start_date
    pagination = query.order_by(Calendar.start_date.asc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    calendar_events = pagination.items
    
    # Get all unique venues and start dates for filter dropdowns
    all_events = Calendar.query.all()
    venues = sorted(list(set([event.venue for event in all_events if event.venue])))
    start_dates = sorted(list(set([
        event.start_date.strftime('%d/%m/%Y') 
        for event in all_events 
        if event.start_date
    ])))
    
    return render_template('calendar.html', 
                         calendar_events=calendar_events, 
                         pagination=pagination,
                         search=search,
                         start_date_filter=start_date_filter,
                         venue_filter=venue_filter,
                         all_venues=venues,
                         all_start_dates=start_dates)

@app.route('/calendar/delete/<int:event_id>', methods=['POST'])
@login_required
def delete_calendar_event(event_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'})
    
    try:
        event = Calendar.query.get_or_404(event_id)
        db.session.delete(event)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Calendar event deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error deleting event: {str(e)}'})

@app.route('/calendar/add', methods=['GET', 'POST'])
@login_required
def add_calendar_event():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('calendar'))
    
    if request.method == 'POST':
        activity = request.form['activity']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        venue = request.form['venue']
        
        # Validate required fields
        if not activity or not start_date:
            flash('Activity and start date are required.', 'error')
            return render_template('add_calendar_event.html')
        
        try:
            # Parse dates
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
            
            # Validate that end date is not before start date
            if end_date_obj and end_date_obj < start_date_obj:
                flash('End date cannot be before start date.', 'error')
                return render_template('add_calendar_event.html')
            
            new_event = Calendar(
                activity=activity,
                start_date=start_date_obj,
                end_date=end_date_obj,
                venue=venue
            )
            db.session.add(new_event)
            db.session.commit()
            
            flash('Calendar event added successfully!', 'success')
            return redirect(url_for('calendar'))
            
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
            return render_template('add_calendar_event.html')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding calendar event: {str(e)}', 'error')
            return render_template('add_calendar_event.html')
    
    return render_template('add_calendar_event.html')

@app.route('/calendar/edit/<int:event_id>', methods=['GET', 'POST'])
@login_required
def edit_calendar_event(event_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('calendar'))
    
    event = Calendar.query.get_or_404(event_id)
    
    if request.method == 'POST':
        activity = request.form['activity']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        venue = request.form['venue']
        
        # Validate required fields
        if not activity or not start_date:
            flash('Activity and start date are required.', 'error')
            return render_template('edit_calendar_event.html', event=event)
        
        try:
            # Parse dates
            start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None
            
            # Validate that end date is not before start date
            if end_date_obj and end_date_obj < start_date_obj:
                flash('End date cannot be before start date.', 'error')
                return render_template('edit_calendar_event.html', event=event)
            
            event.activity = activity
            event.start_date = start_date_obj
            event.end_date = end_date_obj
            event.venue = venue
            
            db.session.commit()
            flash('Calendar event updated successfully!', 'success')
            return redirect(url_for('calendar'))
            
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
            return render_template('edit_calendar_event.html', event=event)
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating calendar event: {str(e)}', 'error')
            return render_template('edit_calendar_event.html', event=event)
    
    return render_template('edit_calendar_event.html', event=event)

@app.route('/meets')
@login_required
def meets():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    meets_list = Meet.query.all()
    return render_template('meets.html', meets=meets_list)

@app.route('/meet/add', methods=['GET', 'POST'])
@login_required
def add_meet():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('meets'))
    
    if request.method == 'POST':
        meet_name = request.form['meet_name']
        meet_code = request.form['meet_code']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        facility = request.form['facility']
        location = request.form['location']
        
        new_meet = Meet(
            meet_name=meet_name,
            meet_code=meet_code,
            start_date=datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None,
            end_date=datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None,
            facility=facility,
            location=location
        )
        db.session.add(new_meet)
        db.session.commit()
        
        flash('Meet added successfully!', 'success')
        return redirect(url_for('meets'))
    
    return render_template('add_meet.html')

@app.route('/meet/edit/<int:meet_id>', methods=['GET', 'POST'])
@login_required
def edit_meet(meet_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('meets'))
    
    meet = Meet.query.get_or_404(meet_id)
    
    if request.method == 'POST':
        meet.meet_name = request.form['meet_name']
        meet.meet_code = request.form['meet_code']
        meet.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date() if request.form['start_date'] else None
        meet.end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date() if request.form['end_date'] else None
        meet.facility = request.form['facility']
        meet.location = request.form['location']
        
        db.session.commit()
        flash('Meet updated successfully!', 'success')
        return redirect(url_for('meets'))
    
    return render_template('edit_meet.html', meet=meet)

@app.route('/meet/delete/<int:meet_id>', methods=['POST'])
@login_required
def delete_meet(meet_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('meets'))
    
    meet = Meet.query.get_or_404(meet_id)
    db.session.delete(meet)
    db.session.commit()
    
    return jsonify({'message': 'Meet deleted successfully'})

@app.route('/performances')
@login_required
def performances():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    # Get filter parameters from request
    search = request.args.get('search', '').strip()
    athlete_id = request.args.get('athlete_id', '').strip()
    event_id = request.args.get('event_id', '').strip()
    meet_id = request.args.get('meet_id', '').strip()
    team_id = request.args.get('team_id', '').strip()
    date_from = request.args.get('date_from', '').strip()
    date_to = request.args.get('date_to', '').strip()
    sort_by = request.args.get('sort_by', 'date_done').strip()
    sort_order = request.args.get('sort_order', 'desc').strip()
    
    # Start with base query
    query = db.session.query(Performance).join(
        Athlete, Performance.athlete_id == Athlete.id
    ).join(
        Event, Performance.event_id == Event.id
    ).join(
        Meet, Performance.meet_id == Meet.id
    ).outerjoin(
        Team, Performance.team_id == Team.id
    )
    
    # Apply filters
    if search:
        search_term = f"%{search}%"
        query = query.filter(
            db.or_(
                Athlete.first_name.ilike(search_term),
                Athlete.last_name.ilike(search_term),
                Event.event_code.ilike(search_term),
                Event.event_name.ilike(search_term),
                Meet.meet_name.ilike(search_term)
            )
        )
    
    if athlete_id:
        query = query.filter(Performance.athlete_id == athlete_id)
    
    if event_id:
        query = query.filter(Performance.event_id == event_id)
    
    if meet_id:
        query = query.filter(Performance.meet_id == meet_id)
    
    if team_id:
        query = query.filter(Performance.team_id == team_id)
    
    if date_from:
        query = query.filter(Performance.date_done >= date_from)
    
    if date_to:
        query = query.filter(Performance.date_done <= date_to)
    
    # Apply sorting
    if sort_by == 'athlete':
        if sort_order == 'asc':
            query = query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc())
        else:
            query = query.order_by(Athlete.first_name.desc(), Athlete.last_name.desc())
    elif sort_by == 'event':
        if sort_order == 'asc':
            query = query.order_by(Event.event_code.asc())
        else:
            query = query.order_by(Event.event_code.desc())
    elif sort_by == 'mark':
        if sort_order == 'asc':
            query = query.order_by(Performance.mark.asc())
        else:
            query = query.order_by(Performance.mark.desc())
    elif sort_by == 'meet':
        if sort_order == 'asc':
            query = query.order_by(Meet.meet_name.asc())
        else:
            query = query.order_by(Meet.meet_name.desc())
    elif sort_by == 'date_done':
        if sort_order == 'asc':
            query = query.order_by(Performance.date_done.asc())
        else:
            query = query.order_by(Performance.date_done.desc())
    else:  # default sorting
        query = query.order_by(Performance.date_done.desc())
    
    performances_list = query.all()
    
    # Get filter options
    athletes = Athlete.query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc()).all()
    
    # Sort events: numbers only first, then numbers+letters, then letters only
    def event_sort_key(event):
        display_name = event.event_code or event.event_name or ""
        if not display_name:
            return (2, 0, display_name)  # 2 for empty names
        
        # Check if it's numbers only
        if display_name.isdigit():
            return (0, int(display_name), display_name)  # 0 for numbers only
        
        # Check if it starts with a number
        if display_name[0].isdigit():
            # Extract the number part and convert to int for numerical sorting
            import re
            number_match = re.match(r'(\d+)', display_name)
            if number_match:
                return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
        
        return (2, 0, display_name)  # 2 for letters only
    
    events = sorted(Event.query.all(), key=event_sort_key)
    meets = Meet.query.order_by(Meet.meet_name.asc()).all()
    teams = Team.query.order_by(Team.team_name.asc()).all()
    
    # Format marks for display
    for performance in performances_list:
        if performance.mark and performance.event and is_running_event(performance.event.event_code):
            performance.display_mark = convert_seconds_to_time_format(performance.mark)
        else:
            performance.display_mark = performance.mark
    
    return render_template('performances.html', 
                         performances=performances_list,
                         athletes=athletes,
                         events=events,
                         meets=meets,
                         teams=teams,
                         filters={
                             'search': search,
                             'athlete_id': athlete_id,
                             'event_id': event_id,
                             'meet_id': meet_id,
                             'team_id': team_id,
                             'date_from': date_from,
                             'date_to': date_to,
                             'sort_by': sort_by,
                             'sort_order': sort_order
                         })

@app.route('/performance/add', methods=['GET', 'POST'])
@login_required
def add_performance():
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('performances'))
    if request.method == 'POST':
        try:
            athlete_id = request.form['athlete_id']
            event_id = request.form['event_id']
            meet_id = request.form['meet_id']
            team_id = request.form['team_id']
            mark_input = request.form['mark']
            wind = request.form['wind']
            date_done = request.form['date_done']
            
            # Get event code to determine if it's a running event
            event = Event.query.get(event_id)
            event_code = event.event_code if event else None
            
            # Process mark based on event type
            mark_value = None
            if mark_input and mark_input.strip():
                if is_running_event(event_code):
                    # For running events, convert time format to seconds
                    mark_value = convert_time_format_to_seconds(mark_input)
                    if mark_value is None:
                        flash('Invalid time format. Use mm:ss.00 or seconds format.', 'error')
                        return redirect(url_for('add_performance'))
                else:
                    # For field events, store as float
                    try:
                        mark_value = float(mark_input)
                    except ValueError:
                        flash('Invalid mark format for field event.', 'error')
                        return redirect(url_for('add_performance'))
            
            new_performance = Performance(
                athlete_id=athlete_id,
                event_id=event_id,
                meet_id=meet_id,
                team_id=team_id if team_id else None,
                mark=mark_value,
                wind=float(wind) if wind else None,
                date_done=datetime.strptime(date_done, '%Y-%m-%d').date() if date_done else None
            )
            db.session.add(new_performance)
            db.session.commit()
            
            flash('Performance added successfully!', 'success')
            return redirect(url_for('performances'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding performance: {str(e)}', 'error')
            return redirect(url_for('add_performance'))
    
    athletes = Athlete.query.all()
    
    # Sort events: numbers only first, then numbers+letters, then letters only
    def event_sort_key(event):
        display_name = event.event_code or event.event_name or ""
        if not display_name:
            return (2, 0, display_name)  # 2 for empty names
        
        # Check if it's numbers only
        if display_name.isdigit():
            return (0, int(display_name), display_name)  # 0 for numbers only
        
        # Check if it starts with a number
        if display_name[0].isdigit():
            # Extract the number part and convert to int for numerical sorting
            import re
            number_match = re.match(r'(\d+)', display_name)
            if number_match:
                return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
        
        return (2, 0, display_name)  # 2 for letters only
    
    events = sorted(Event.query.all(), key=event_sort_key)
    
    meets = Meet.query.all()
    teams = Team.query.all()
    
    return render_template('add_performance.html', 
                         athletes=athletes, 
                         events=events, 
                         meets=meets, 
                         teams=teams)

def is_running_event(event_code):
    """Check if an event is a running event (time-based)"""
    if not event_code:
        return False
    
    # Running events are numeric or have 'H' for hurdles
    running_events = ['80', '100', '150', '200', '400', '800', '1500', '3000', '5000', '100H', '110H', '400H']
    return event_code in running_events

def convert_seconds_to_time_format(seconds):
    """Convert seconds to mm:ss.00 format for display"""
    if seconds is None or seconds <= 0:
        return "N/A"
    
    # For running events, if greater than or equal to 60 seconds, convert to mm:ss.00 format
    if seconds >= 60:
        minutes = int(seconds // 60)
        remaining_seconds = seconds % 60
        return f"{minutes}:{remaining_seconds:05.2f}"
    else:
        return f"{seconds:.2f}"

def convert_time_format_to_seconds(time_str):
    """Convert mm:ss.00 format to seconds for storage"""
    if not time_str or time_str.strip() == '':
        return None
    
    time_str = time_str.strip()
    
    # If it's already a number (seconds), return as float
    try:
        return float(time_str)
    except ValueError:
        pass
    
    # Check if it contains colon (mm:ss.00 format)
    if ':' in time_str:
        mark_parts = time_str.split(':')
        if len(mark_parts) > 1:
            try:
                minutes = float(mark_parts[0])
                seconds = float(mark_parts[1])
                return minutes * 60 + seconds
            except ValueError:
                return None
    
    return None

@app.route('/performance/edit/<int:performance_id>', methods=['GET', 'POST'])
@login_required
def edit_performance(performance_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('performances'))
    
    performance = Performance.query.get_or_404(performance_id)
    
    if request.method == 'POST':
        try:
            # Get form data
            athlete_id = request.form['athlete_id']
            event_id = request.form['event_id']
            meet_id = request.form['meet_id']
            team_id = request.form['team_id']
            mark_input = request.form['mark']
            wind = request.form['wind']
            date_done = request.form['date_done']
            
            # Get event code to determine if it's a running event
            event = Event.query.get(event_id)
            event_code = event.event_code if event else None
            
            # Process mark based on event type
            if mark_input and mark_input.strip():
                if is_running_event(event_code):
                    # For running events, convert time format to seconds
                    mark_seconds = convert_time_format_to_seconds(mark_input)
                    if mark_seconds is not None:
                        performance.mark = mark_seconds
                    else:
                        flash('Invalid time format. Use mm:ss.00 or seconds format.', 'error')
                        return redirect(url_for('edit_performance', performance_id=performance_id))
                else:
                    # For field events, store as float
                    try:
                        performance.mark = float(mark_input)
                    except ValueError:
                        flash('Invalid mark format for field event.', 'error')
                        return redirect(url_for('edit_performance', performance_id=performance_id))
            else:
                performance.mark = None
            
            # Update other fields
            performance.athlete_id = athlete_id
            performance.event_id = event_id
            performance.meet_id = meet_id
            performance.team_id = team_id if team_id else None
            performance.wind = float(wind) if wind else None
            performance.date_done = datetime.strptime(date_done, '%Y-%m-%d').date() if date_done else None
            
            db.session.commit()
            flash('Performance updated successfully!', 'success')
            return redirect(url_for('performances'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating performance: {str(e)}', 'error')
            return redirect(url_for('edit_performance', performance_id=performance_id))
    
    # GET request - show edit form
    athletes = Athlete.query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc()).all()
    
    # Sort events: numbers only first, then numbers+letters, then letters only
    def event_sort_key(event):
        display_name = event.event_code or event.event_name or ""
        if not display_name:
            return (2, 0, display_name)  # 2 for empty names
        
        # Check if it's numbers only
        if display_name.isdigit():
            return (0, int(display_name), display_name)  # 0 for numbers only
        
        # Check if it starts with a number
        if display_name[0].isdigit():
            # Extract the number part and convert to int for numerical sorting
            import re
            number_match = re.match(r'(\d+)', display_name)
            if number_match:
                return (1, int(number_match.group(1)), display_name)  # 1 for numbers+letters
        
        return (2, 0, display_name)  # 2 for letters only
    
    events = sorted(Event.query.all(), key=event_sort_key)
    meets = Meet.query.all()
    teams = Team.query.all()
    
    # Format mark for display
    display_mark = performance.mark
    if performance.mark and performance.event and is_running_event(performance.event.event_code):
        display_mark = convert_seconds_to_time_format(performance.mark)
    
    return render_template('edit_performance.html', 
                         performance=performance,
                         display_mark=display_mark,
                         athletes=athletes, 
                         events=events, 
                         meets=meets, 
                         teams=teams)

@app.route('/performance/delete/<int:performance_id>', methods=['POST'])
@login_required
def delete_performance(performance_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'}), 403
    
    try:
        performance = Performance.query.get_or_404(performance_id)
        db.session.delete(performance)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Performance deleted successfully!'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error deleting performance'}), 500

@app.route('/api/athlete_events/<int:athlete_id>', methods=['POST'])
@login_required
def add_athlete_event(athlete_id):
    data = request.get_json()
    event_id = data.get('event_id')
    
    # Check if athlete event already exists
    existing = AthleteEvent.query.filter_by(athlete_id=athlete_id, event_id=event_id).first()
    if existing:
        return jsonify({'error': 'Athlete already participates in this event'}), 400
    
    new_athlete_event = AthleteEvent(athlete_id=athlete_id, event_id=event_id)
    db.session.add(new_athlete_event)
    db.session.commit()
    
    return jsonify({'message': 'Event added successfully'})

@app.route('/api/athlete_bio/<int:athlete_id>', methods=['POST'])
@login_required
def update_athlete_bio(athlete_id):
    # Check if user is admin or if athlete is editing their own bio
    if not current_user.is_authenticated:
        return jsonify({'error': 'Authentication required'}), 401
    
    if current_user.role == 'admin':
        # Admin can edit any athlete's bio
        pass
    elif current_user.role == 'athlete':
        # Athletes can only edit their own bio
        # We need to find the athlete record that matches the current user
        athlete = Athlete.query.filter_by(email=current_user.username).first()
        if not athlete or athlete.id != athlete_id:
            return jsonify({'error': 'You can only edit your own bio'}), 403
    else:
        return jsonify({'error': 'Insufficient permissions'}), 403
    
    data = request.get_json()
    bio = data.get('bio')
    
    existing_bio = AthleteBio.query.filter_by(athlete_id=athlete_id).first()
    if existing_bio:
        existing_bio.bio = bio
    else:
        new_bio = AthleteBio(athlete_id=athlete_id, bio=bio)
        db.session.add(new_bio)
    
    db.session.commit()
    return jsonify({'message': 'Bio updated successfully'})

@app.route('/api/athlete_pb/<int:athlete_id>', methods=['POST'])
@login_required
def add_athlete_pb(athlete_id):
    data = request.get_json()
    event_id = data.get('event_id')
    pb = data.get('pb')
    
    # Check if PB already exists for this athlete and event
    existing_pb = AthletePB.query.filter_by(athlete_id=athlete_id, event_id=event_id).first()
    if existing_pb:
        existing_pb.pb = float(pb)
    else:
        new_pb = AthletePB(athlete_id=athlete_id, event_id=event_id, pb=float(pb))
        db.session.add(new_pb)
    
    db.session.commit()
    return jsonify({'message': 'Personal best updated successfully'})

@app.route('/users')
@login_required
def users():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    users_list = User.query.order_by(User.created_at.desc()).all()
    return render_template('users.html', users=users_list)

@app.route('/user/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('users'))
    
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        username = request.form['username']
        role = request.form['role']
        new_password = request.form['new_password']
        
        # Check if username is already taken by another user
        existing_user = User.query.filter_by(username=username).first()
        if existing_user and existing_user.id != user_id:
            flash('Username already exists', 'error')
            return render_template('edit_user.html', user=user)
        
        # Update user information
        user.username = username
        user.role = role
        
        # Update password if provided
        if new_password:
            user.password = generate_password_hash(new_password)
        
        db.session.commit()
        flash('User updated successfully!', 'success')
        return redirect(url_for('users'))
    
    return render_template('edit_user.html', user=user)

@app.route('/user/delete/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('users'))
    
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        return jsonify({'error': 'You cannot delete your own account'}), 400
    
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': 'User deleted successfully'})

@app.route('/rankings')
def rankings():
    # Get filter parameters
    event_code = request.args.get('event_code')
    gender = request.args.get('gender')
    wind = request.args.get('wind')
    category_id = request.args.get('category_id', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Set default values if not provided
    if not event_code:
        event_code = '100'  # Default to event code '100'
    if not gender:
        gender = 'F'  # Default to Female
    
    # Set default dates if not provided
    from datetime import date, timedelta
    today = date.today()
    one_year_ago = today - timedelta(days=365)
    
    if not start_date:
        start_date = one_year_ago.strftime('%Y-%m-%d')
    if not end_date:
        end_date = today.strftime('%Y-%m-%d')
    
    # Build the base query with joins
    query = db.session.query(
        Event.event_code,
        Performance.mark,
        Performance.wind,
        Athlete.first_name,
        Athlete.last_name,
        Athlete.birth_date,
        Athlete.gender,
        Meet.meet_name,
        Performance.date_done,
        Team.team_name
    ).join(
        Athlete, Performance.athlete_id == Athlete.id
    ).join(
        Event, Performance.event_id == Event.id
    ).join(
        Meet, Performance.meet_id == Meet.id
    ).outerjoin(
        Team, Performance.team_id == Team.id
    )
    
    # Apply filters
    if event_code:
        query = query.filter(Event.event_code == event_code)
    if gender:
        query = query.filter(Athlete.gender == gender)
    if wind:
        if wind == 'wind_legal':
            query = query.filter(Performance.wind <= 2.0)
        elif wind == 'wind_illegal':
            query = query.filter(Performance.wind > 2.0)
        elif wind == 'no_wind':
            query = query.filter(Performance.wind.is_(None))
    if start_date:
        query = query.filter(Performance.date_done >= start_date)
    if end_date:
        query = query.filter(Performance.date_done <= end_date)
    
    # Apply category filter if specified
    if category_id:
        category = Category.query.get(category_id)
        if category:
            # Calculate age at the time of performance
            from datetime import date
            query = query.filter(
                db.func.extract('year', Performance.date_done) - 
                db.func.extract('year', Athlete.birth_date) >= category.low_age
            ).filter(
                db.func.extract('year', Performance.date_done) - 
                db.func.extract('year', Athlete.birth_date) <= category.high_age
            )
    
    # Order by mark - field events in descending order, track events in ascending order
    field_events = ['LJ', 'HJ', 'TJ', 'DT', 'SP', 'JT']
    if event_code in field_events:
        query = query.order_by(Performance.mark.desc())  # Higher is better for field events
    else:
        query = query.order_by(Performance.mark.asc())   # Lower is better for track events
    
    # Execute query
    rankings_data = query.all()
    
    # Get filter options
    events = Event.query.order_by(Event.event_code).all()
    categories = Category.query.order_by(Category.low_age).all()
    
    return render_template('rankings.html', 
                         rankings=rankings_data,
                         events=events,
                         categories=categories,
                                                   filters={
                              'event_code': event_code,
                              'gender': gender,
                              'wind': wind,
                              'category_id': category_id,
                              'start_date': start_date,
                              'end_date': end_date
                          })

@app.route('/download_rankings_pdf')
def download_rankings_pdf():
    # Get filter parameters (same as rankings route)
    event_code = request.args.get('event_code')
    gender = request.args.get('gender')
    wind = request.args.get('wind')
    category_id = request.args.get('category_id', type=int)
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    
    # Set default values if not provided
    if not event_code:
        event_code = '100'
    if not gender:
        gender = 'F'
    
    # Set default dates if not provided
    from datetime import date, timedelta
    today = date.today()
    one_year_ago = today - timedelta(days=365)
    
    if not start_date:
        start_date = one_year_ago.strftime('%Y-%m-%d')
    if not end_date:
        end_date = today.strftime('%Y-%m-%d')
    
    # Build the same query as rankings route
    query = db.session.query(
        Event.event_code,
        Performance.mark,
        Performance.wind,
        Athlete.first_name,
        Athlete.last_name,
        Athlete.birth_date,
        Athlete.gender,
        Meet.meet_name,
        Performance.date_done,
        Team.team_name
    ).join(
        Athlete, Performance.athlete_id == Athlete.id
    ).join(
        Event, Performance.event_id == Event.id
    ).join(
        Meet, Performance.meet_id == Meet.id
    ).outerjoin(
        Team, Performance.team_id == Team.id
    )
    
    # Apply filters
    if event_code:
        query = query.filter(Event.event_code == event_code)
    if gender:
        query = query.filter(Athlete.gender == gender)
    if wind:
        if wind == 'wind_legal':
            query = query.filter(Performance.wind <= 2.0)
        elif wind == 'wind_illegal':
            query = query.filter(Performance.wind > 2.0)
        elif wind == 'no_wind':
            query = query.filter(Performance.wind.is_(None))
    if start_date:
        query = query.filter(Performance.date_done >= start_date)
    if end_date:
        query = query.filter(Performance.date_done <= end_date)
    
    # Apply category filter if specified
    if category_id:
        category = Category.query.get(category_id)
        if category:
            query = query.filter(
                db.func.extract('year', Performance.date_done) - 
                db.func.extract('year', Athlete.birth_date) >= category.low_age
            ).filter(
                db.func.extract('year', Performance.date_done) - 
                db.func.extract('year', Athlete.birth_date) <= category.high_age
            )
    
    # Order by mark - field events in descending order, track events in ascending order
    field_events = ['LJ', 'HJ', 'TJ', 'DT', 'SP', 'JT']
    if event_code in field_events:
        query = query.order_by(Performance.mark.desc())
    else:
        query = query.order_by(Performance.mark.asc())
    
    # Execute query
    rankings_data = query.all()
    
    # Get category name for title
    category_name = "All Categories"
    if category_id:
        category = Category.query.get(category_id)
        if category:
            category_name = category.category_name
    
    # Generate title
    gender_text = "Male" if gender == 'M' else "Female" if gender == 'F' else "All Genders"
    title = f"MVP rankings for {event_code} {category_name} {gender_text} for {start_date} to {end_date}"
    
    # Create PDF
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        spaceAfter=20,
        alignment=1  # Center alignment
    )
    
    # Add title
    elements.append(Paragraph(title, title_style))
    elements.append(Spacer(1, 20))
    
    if rankings_data:
        # Prepare table data
        table_data = [['Rank', 'Event', 'Mark', 'Wind', 'Athlete', 'Age', 'Gender', 'Team', 'Meet', 'Date']]
        
        for i, ranking in enumerate(rankings_data, 1):
            age = ranking.date_done.year - ranking.birth_date.year if ranking.birth_date and ranking.date_done else 'N/A'
            gender_text = "Male" if ranking.gender == 'M' else "Female" if ranking.gender == 'F' else '-'
            wind_text = f"{ranking.wind:.1f}" if ranking.wind else '-'
            date_text = ranking.date_done.strftime('%d/%m/%Y') if ranking.date_done else 'N/A'
            
            table_data.append([
                str(i),
                ranking.event_code or 'N/A',
                f"{ranking.mark:.2f}" if ranking.mark else 'N/A',
                wind_text,
                f"{ranking.first_name} {ranking.last_name}",
                str(age) if age != 'N/A' else 'N/A',
                gender_text,
                ranking.team_name or 'N/A',
                ranking.meet_name or 'N/A',
                date_text
            ])
        
        # Create table
        table = Table(table_data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(table)
    else:
        # No data message
        no_data_style = ParagraphStyle(
            'NoData',
            parent=styles['Normal'],
            fontSize=12,
            alignment=1
        )
        elements.append(Paragraph("No rankings found for the selected criteria.", no_data_style))
    
    # Build PDF
    doc.build(elements)
    buffer.seek(0)
    
    # Generate filename
    filename = f"MVP_Rankings_{event_code}_{category_name.replace(' ', '_')}_{gender_text}_{start_date}_to_{end_date}.pdf"
    
    return send_file(
        buffer,
        as_attachment=True,
        download_name=filename,
        mimetype='application/pdf'
    )

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        
        # Basic validation
        if not all([name, email, subject, message]):
            flash('Please fill in all required fields.', 'error')
            return render_template('contact.html')
        
        # Here you would typically:
        # 1. Save to database
        # 2. Send email notification
        # 3. Log the contact request
        
        # For now, we'll just show a success message
        flash(f'Thank you for your message, {name}! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html')

@app.route('/mvp_history')
def mvp_history():
    return render_template('mvp_history.html')

@app.route('/club_registration', methods=['GET', 'POST'])
def club_registration():
    if request.method == 'POST':
        try:
            # Get form data from the new membership form
            form_data = {
                'name': request.form.get('name', ''),
                'surname': request.form.get('surname', ''),
                'gender': request.form.get('gender', ''),
                'dob': request.form.get('dob', ''),
                'address': request.form.get('address', ''),
                'phone': request.form.get('phone', ''),
                'email': request.form.get('email', ''),
                'age': request.form.get('age', ''),
                'medical': request.form.get('medical', ''),
                'height': request.form.get('height', ''),
                'weight': request.form.get('weight', ''),
                'covid_vaccination': request.form.get('covid_vaccination', ''),
                'doctors_clearance': request.form.get('doctors_clearance', ''),
                'school': request.form.get('school', ''),
                'grade': request.form.get('grade', ''),
                'mother': request.form.get('mother', ''),
                'mother_address': request.form.get('mother_address', ''),
                'mother_phone': request.form.get('mother_phone', ''),
                'mother_email': request.form.get('mother_email', ''),
                'father': request.form.get('father', ''),
                'father_address': request.form.get('father_address', ''),
                'father_phone': request.form.get('father_phone', ''),
                'father_email': request.form.get('father_email', ''),
                'parent_signature': request.form.get('parent_signature', ''),
                'parent_date': request.form.get('parent_date', ''),
                'registration_date': datetime.now().strftime('%Y-%m-%d'),
                # Events table data
                'event1': request.form.get('event1', ''),
                'pb1': request.form.get('pb1', ''),
                'date1': request.form.get('date1', ''),
                'meet1': request.form.get('meet1', ''),
                'event2': request.form.get('event2', ''),
                'pb2': request.form.get('pb2', ''),
                'date2': request.form.get('date2', ''),
                'meet2': request.form.get('meet2', ''),
                'event3': request.form.get('event3', ''),
                'pb3': request.form.get('pb3', ''),
                'date3': request.form.get('date3', ''),
                'meet3': request.form.get('meet3', ''),
                'event4': request.form.get('event4', ''),
                'pb4': request.form.get('pb4', ''),
                'date4': request.form.get('date4', ''),
                'meet4': request.form.get('meet4', ''),
                'event5': request.form.get('event5', ''),
                'pb5': request.form.get('pb5', ''),
                'date5': request.form.get('date5', ''),
                'meet5': request.form.get('meet5', ''),
                # Membership type
                'membership_type': request.form.get('membership_type', '')
            }
            
            # Generate filled PDF
            pdf_path = generate_filled_registration_pdf(form_data)
            
            # Send email with PDF attachment (this won't throw exceptions)
            try:
                send_registration_email(form_data, pdf_path)
                flash('Registration submitted successfully! You will receive a confirmation email shortly.', 'success')
            except Exception as email_error:
                print(f"Email sending failed: {email_error}")
                flash('Registration submitted successfully! The form has been saved locally. Email notification requires configuration.', 'warning')
            
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f'Error submitting registration: {str(e)}', 'error')
            return render_template('473_mvp_membership_form.html')
    
    return render_template('473_mvp_membership_form.html')

@app.route('/coaches')
def coaches():
    coaches_list = Coach.query.order_by(Coach.role.asc(), Coach.last_name.asc()).all()
    return render_template('coaches.html', coaches=coaches_list)

@app.route('/coach/<int:coach_id>')
def coach_detail(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    return render_template('coach_detail.html', coach=coach)

@app.route('/coach/edit/<int:coach_id>', methods=['GET', 'POST'])
@login_required
def edit_coach(coach_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('coaches'))
    
    coach = Coach.query.get_or_404(coach_id)
    
    if request.method == 'POST':
        coach.first_name = request.form['first_name']
        coach.last_name = request.form['last_name']
        coach.gender = request.form['gender']
        coach.bio = request.form['bio']
        coach.role = request.form['role']
        coach.area = request.form['area']
        
        # Handle image upload
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                # Check file type
                allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    # Create filename based on coach name
                    filename = f"{coach.first_name.lower()}_{coach.last_name.lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
                    filename = secure_filename(filename)
                    filepath = os.path.join(app.static_folder, 'athlete_photos', filename)
                    
                    # Save the file
                    file.save(filepath)
                    flash(f'Profile image uploaded successfully!', 'success')
                else:
                    flash('Invalid file type. Please upload a PNG, JPG, JPEG, or GIF file.', 'error')
        
        db.session.commit()
        flash('Coach updated successfully!', 'success')
        return redirect(url_for('coaches'))
    
    return render_template('edit_coach.html', coach=coach)

@app.route('/coach/delete/<int:coach_id>', methods=['POST'])
@login_required
def delete_coach(coach_id):
    if not current_user.is_authenticated or current_user.role != 'admin':
        return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'})
    
    coach = Coach.query.get_or_404(coach_id)
    db.session.delete(coach)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Coach deleted successfully'})

@app.route('/management')
def management():
    # Get directors and executives from the management table
    directors = Management.query.filter_by(role='director').order_by(Management.last_name.asc()).all()
    executives = Management.query.filter_by(role='executive').order_by(Management.last_name.asc()).all()
    
    return render_template('management.html', directors=directors, executives=executives)

@app.route('/management/add', methods=['GET', 'POST'])
@login_required
def add_management():
    if not is_admin_role(current_user.role):
        flash('Access denied. Administrative privileges required.', 'error')
        return redirect(url_for('management'))
    
    if request.method == 'POST':
        # Handle image upload
        image_link = None
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    filename = f"{request.form['first_name'].lower()}_{request.form['last_name'].lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
                    filename = secure_filename(filename)
                    filepath = os.path.join(app.static_folder, 'management_photos', filename)
                    
                    # Create directory if it doesn't exist
                    os.makedirs(os.path.dirname(filepath), exist_ok=True)
                    
                    file.save(filepath)
                    image_link = filename
        
        # Parse joined_date
        joined_date = datetime.strptime(request.form['joined_date'], '%Y-%m-%d').date()
        
        new_member = Management(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            role=request.form['role'],
            position=request.form['position'],
            bio=request.form['bio'],
            email=request.form['email'],
            phone=request.form['phone'],
            image_link=image_link,
            joined_date=joined_date
        )
        
        db.session.add(new_member)
        db.session.commit()
        flash('Management member added successfully!', 'success')
        return redirect(url_for('management'))
    
    return render_template('add_management.html')

@app.route('/management/edit/<int:member_id>', methods=['GET', 'POST'])
@login_required
def edit_management(member_id):
    if not is_admin_role(current_user.role):
        flash('Access denied. Administrative privileges required.', 'error')
        return redirect(url_for('management'))
    
    member = Management.query.get_or_404(member_id)
    
    if request.method == 'POST':
        member.first_name = request.form['first_name']
        member.last_name = request.form['last_name']
        member.role = request.form['role']
        member.position = request.form['position']
        member.bio = request.form['bio']
        member.email = request.form['email']
        member.phone = request.form['phone']
        member.joined_date = datetime.strptime(request.form['joined_date'], '%Y-%m-%d').date()
        
        # Handle image upload
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
                if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
                    filename = f"{member.first_name.lower()}_{member.last_name.lower()}.{file.filename.rsplit('.', 1)[1].lower()}"
                    filename = secure_filename(filename)
                    filepath = os.path.join(app.static_folder, 'management_photos', filename)
                    
                    # Create directory if it doesn't exist
                    os.makedirs(os.path.dirname(filepath), exist_ok=True)
                    
                    file.save(filepath)
                    member.image_link = filename
        
        db.session.commit()
        flash('Management member updated successfully!', 'success')
        return redirect(url_for('management'))
    
    return render_template('edit_management.html', member=member)

@app.route('/management/delete/<int:member_id>', methods=['POST'])
@login_required
def delete_management(member_id):
    if not is_admin_role(current_user.role):
        return jsonify({'success': False, 'error': 'Access denied. Administrative privileges required.'})
    
    member = Management.query.get_or_404(member_id)
    db.session.delete(member)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Management member deleted successfully'})

@app.route('/management/<int:member_id>')
def management_detail(member_id):
    member = Management.query.get_or_404(member_id)
    return render_template('management_detail.html', member=member)



# Custom template filter for line breaks
@app.template_filter('nl2br')
def nl2br_filter(text):
    if text:
        return text.replace('\n', '<br>')
    return text

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    # Use environment variables for host and port (Heroku will set PORT)
    port = int(os.environ.get('PORT', 5000))
    # Enable debug mode for development (auto-reload on file changes)
    debug_mode = os.environ.get('FLASK_ENV') != 'production'
    app.run(host='0.0.0.0', port=port, debug=debug_mode)
