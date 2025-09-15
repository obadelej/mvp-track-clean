from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from werkzeug.utils import secure_filename
import os
from app import db
from app.models.performance import Performance
from app.models.athlete import Athlete
from app.models.event import Event
from app.models.meet import Meet
from app.models.team import Team
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role, event_sort_key, is_running_event, convert_time_format_to_seconds, convert_seconds_to_time_format
from app.utils.hytek_parser import HytekCSVParser, HytekDataImporter

performances_bp = Blueprint('performances', __name__)

# Configure file upload settings
UPLOAD_FOLDER = 'temp_uploads'
ALLOWED_EXTENSIONS = {'csv', 'txt'}

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@performances_bp.route('/performances')
@login_required
def index():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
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

@performances_bp.route('/performance/add', methods=['GET', 'POST'])
@admin_required
def add():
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
                        return redirect(url_for('performances.add'))
                else:
                    # For field events, store as float
                    try:
                        mark_value = float(mark_input)
                    except ValueError:
                        flash('Invalid mark format for field event.', 'error')
                        return redirect(url_for('performances.add'))
            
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
            return redirect(url_for('performances.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding performance: {str(e)}', 'error')
            return redirect(url_for('performances.add'))
    
    athletes = Athlete.query.all()
    events = sorted(Event.query.all(), key=event_sort_key)
    meets = Meet.query.all()
    teams = Team.query.all()
    
    return render_template('add_performance.html', 
                         athletes=athletes, 
                         events=events, 
                         meets=meets, 
                         teams=teams)

@performances_bp.route('/performance/edit/<int:performance_id>', methods=['GET', 'POST'])
@admin_required
def edit(performance_id):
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
                        return redirect(url_for('performances.edit', performance_id=performance_id))
                else:
                    # For field events, store as float
                    try:
                        performance.mark = float(mark_input)
                    except ValueError:
                        flash('Invalid mark format for field event.', 'error')
                        return redirect(url_for('performances.edit', performance_id=performance_id))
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
            return redirect(url_for('performances.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating performance: {str(e)}', 'error')
            return redirect(url_for('performances.edit', performance_id=performance_id))
    
    # GET request - show edit form
    athletes = Athlete.query.order_by(Athlete.first_name.asc(), Athlete.last_name.asc()).all()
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

@performances_bp.route('/performance/delete/<int:performance_id>', methods=['POST'])
@admin_required_json
def delete(performance_id):
    try:
        performance = Performance.query.get_or_404(performance_id)
        db.session.delete(performance)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Performance deleted successfully!'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': 'Error deleting performance'}), 500

@performances_bp.route('/performances/test-import')
def test_import():
    """Test route to verify blueprint is working"""
    return "Import route is working!"

@performances_bp.route('/performances/import-hytek', methods=['GET', 'POST'])
@admin_required
def import_hytek():
    """Import Hytek Meet Manager CSV file"""
    if request.method == 'POST':
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
        
        file = request.files['file']
        
        # Check if file was selected
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
        
        # Check if file type is allowed
        if not allowed_file(file.filename):
            flash('Invalid file type. Please upload a CSV or TXT file.', 'error')
            return redirect(request.url)
        
        try:
            # Read file content
            csv_content = file.read().decode('utf-8')
            
                        # Parse CSV content
            parser = HytekCSVParser()
            parsed_data = parser.parse_csv(csv_content)
            
            # Import data into database
            importer = HytekDataImporter()
            import_stats = importer.import_data(parsed_data)
            
            # Show success message with import statistics
            success_msg = f"Import completed successfully! "
            success_msg += f"Created: {import_stats['meets_created']} meets, "
            success_msg += f"{import_stats['athletes_created']} athletes (MVP team code only), "
            success_msg += f"{import_stats['teams_created']} teams, "
            success_msg += f"{import_stats['events_created']} events, "
            success_msg += f"{import_stats['performances_created']} performances (MVP team code athletes only)."
            
            if import_stats['errors']:
                error_msg = f" Some errors occurred: {', '.join(import_stats['errors'])}"
                success_msg += error_msg
            
            flash(success_msg, 'success')
            return redirect(url_for('performances.index'))
            
        except Exception as e:
            flash(f'Error importing file: {str(e)}', 'error')
            return redirect(request.url)
    
    # GET request - show import form
    return render_template('import_hytek.html')
