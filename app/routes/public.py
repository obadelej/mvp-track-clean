from flask import Blueprint, render_template, request, flash, redirect, url_for
from datetime import datetime, timedelta
from app.models.athlete import Athlete
from app.models.event import Event
from app.models.meet import Meet
from app.models.performance import Performance
from app.models.calendar import Calendar
from app.models.coach import Coach
from app.models.management import Management
from app.models.news import News

from app.utils.helpers import event_sort_key
from app.services.photo_service import get_athlete_photo_path, get_athlete_fallback_photo

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def index():
    # Get counts from database
    athletes_count = Athlete.query.count()
    events_count = Event.query.count()
    meets_count = Meet.query.count()
    performances_count = Performance.query.count()
    
    # Get recent athletes (limit to 5)
    recent_athletes = Athlete.query.order_by(Athlete.id.desc()).limit(5).all()
    
    # Process athlete photos for recent athletes
    for athlete in recent_athletes:
        photo_path = get_athlete_photo_path(athlete)
        athlete.photo_path = photo_path
        athlete.fallback_photo = get_athlete_fallback_photo(athlete)
    
    # Get recent news (limit to 3)
    recent_news = News.query.order_by(News.date.desc()).limit(3).all()
    
    # Get upcoming calendar events for the next 30 days (limit to 5)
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
                         recent_performances=recent_performances,
                         recent_news=recent_news)

@public_bp.route('/contact', methods=['GET', 'POST'])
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
        return redirect(url_for('public.contact'))
    
    # Get FAQ items for display
    from app.models.faq import FAQ
    faq_items = FAQ.get_all_active()
    
    return render_template('contact.html', faq_items=faq_items)

@public_bp.route('/mvp_history')
def mvp_history():
    from app.models.club_history import ClubHistory
    overview = ClubHistory.get_overview()
    timeline_sections = ClubHistory.get_timeline_sections()
    return render_template('mvp_history.html', overview=overview, timeline_sections=timeline_sections)

@public_bp.route('/club_registration', methods=['GET', 'POST'])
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
            
            # Generate PDF from form data
            from app.services.pdf_service import generate_filled_registration_pdf
            pdf_path = generate_filled_registration_pdf(form_data)
            
            # Send email with PDF attachment
            from app.services.email_service import send_registration_email
            email_sent = send_registration_email(form_data, pdf_path)
            
            if email_sent:
                flash(f'Registration submitted successfully! A PDF copy has been sent to 473mvp@gmail.com. Thank you for registering with 473 MVP Track Club!', 'success')
            else:
                flash(f'Registration information received! However, there was an issue sending the confirmation email. Please contact the club directly.', 'warning')
            
            return redirect(url_for('public.index'))
            
        except Exception as e:
            flash(f'Error submitting registration: {str(e)}', 'error')
            return render_template('473_mvp_membership_form.html')
    
    return render_template('473_mvp_membership_form.html')

@public_bp.route('/coaches')
def coaches():
    coaches_list = Coach.query.order_by(Coach.role.asc(), Coach.last_name.asc()).all()
    return render_template('coaches.html', coaches=coaches_list)

@public_bp.route('/coach/<int:coach_id>')
def coach_detail(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    return render_template('coach_detail.html', coach=coach)

@public_bp.route('/management')
def management():
    # Get directors and executives from the management table
    directors = Management.query.filter_by(role='director').order_by(Management.last_name.asc()).all()
    executives = Management.query.filter_by(role='executive').order_by(Management.last_name.asc()).all()
    
    return render_template('management.html', directors=directors, executives=executives)

@public_bp.route('/management/<int:member_id>')
def management_detail(member_id):
    member = Management.query.get_or_404(member_id)
    return render_template('management_detail.html', member=member)
