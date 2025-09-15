from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models.calendar import Calendar
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role, parse_date_string
import pandas as pd

calendar_bp = Blueprint('calendar', __name__)

@calendar_bp.route('/calendar')
def index():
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

@calendar_bp.route('/calendar/add', methods=['GET', 'POST'])
@admin_required
def add():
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
            return redirect(url_for('calendar.index'))
            
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
            return render_template('add_calendar_event.html')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding calendar event: {str(e)}', 'error')
            return render_template('add_calendar_event.html')
    
    return render_template('add_calendar_event.html')

@calendar_bp.route('/calendar/edit/<int:event_id>', methods=['GET', 'POST'])
@admin_required
def edit(event_id):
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
            return redirect(url_for('calendar.index'))
            
        except ValueError:
            flash('Invalid date format. Please use YYYY-MM-DD format.', 'error')
            return render_template('edit_calendar_event.html', event=event)
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating calendar event: {str(e)}', 'error')
            return render_template('edit_calendar_event.html', event=event)
    
    return render_template('edit_calendar_event.html', event=event)

@calendar_bp.route('/calendar/delete/<int:event_id>', methods=['POST'])
@admin_required_json
def delete(event_id):
    try:
        event = Calendar.query.get_or_404(event_id)
        db.session.delete(event)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Calendar event deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'error': f'Error deleting event: {str(e)}'})

@calendar_bp.route('/import_calendar', methods=['POST'])
@admin_required_json
def import_calendar():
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
                
                # Process the date using the helper function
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
