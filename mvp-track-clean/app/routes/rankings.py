from flask import Blueprint, render_template, request, send_file
from datetime import date, timedelta
from app import db
from app.models.performance import Performance
from app.models.athlete import Athlete
from app.models.event import Event
from app.models.meet import Meet
from app.models.team import Team
from app.models.category import Category
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from io import BytesIO

rankings_bp = Blueprint('rankings', __name__)

@rankings_bp.route('/rankings')
def index():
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

@rankings_bp.route('/download_rankings_pdf')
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
