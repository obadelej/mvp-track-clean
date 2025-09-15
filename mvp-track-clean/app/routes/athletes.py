from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, current_app
from flask_login import login_required, current_user
from datetime import datetime, date
from app import db
from app.models.athlete import Athlete, AthleteEvent, AthleteBio, AthletePB
from app.models.event import Event
from app.models.team import Team
from app.models.performance import Performance
from app.models.meet import Meet
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role, event_sort_key
from app.services.photo_service import get_athlete_photo_path, get_athlete_fallback_photo, save_athlete_photo
import os
import pandas as pd
from io import BytesIO

athletes_bp = Blueprint('athletes', __name__)

@athletes_bp.route('/athletes')
def index():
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
    
    if age_group:
        # Calculate age based on birth_date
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
    
    team_list = []
    
    # Process athlete photos
    for athlete in athletes_list:
        photo_path = get_athlete_photo_path(athlete)
        athlete.photo_path = photo_path
        athlete.fallback_photo = get_athlete_fallback_photo(athlete)
    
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

@athletes_bp.route('/athlete/<int:athlete_id>')
def detail(athlete_id):
    athlete = Athlete.query.get_or_404(athlete_id)
    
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
    
    # Get athlete photo
    photo_path = get_athlete_photo_path(athlete)
    
    return render_template('athlete_detail.html', 
                         athlete=athlete, 
                         events=events, 
                         teams=teams,
                         athlete_events=athlete_events,
                         athlete_bio=athlete_bio,
                         athlete_pbs=athlete_pbs,
                         performances=performances,
                         photo_path=photo_path)

@athletes_bp.route('/athlete/add', methods=['GET', 'POST'])
@admin_required
def add():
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
        return redirect(url_for('athletes.index'))
    
    return render_template('add_athlete.html')

@athletes_bp.route('/athlete/edit/<int:athlete_id>', methods=['GET', 'POST'])
@admin_required
def edit(athlete_id):
    athlete = Athlete.query.get_or_404(athlete_id)
    
    if request.method == 'POST':
        try:
            athlete.first_name = request.form['first_name']
            athlete.last_name = request.form['last_name']
            
            # Handle birth_date with proper error handling
            birth_date_str = request.form['birth_date']
            if birth_date_str:
                try:
                    athlete.birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
                except ValueError:
                    flash('Invalid birth date format. Please use YYYY-MM-DD format.', 'error')
                    return render_template('edit_athlete.html', athlete=athlete)
            else:
                athlete.birth_date = None
                
            athlete.gender = request.form['gender']
            athlete.phone = request.form['phone']
            athlete.email = request.form['email']
            athlete.address = request.form['address']
            
            # Handle image upload
            if 'profile_image' in request.files:
                file = request.files['profile_image']
                if file and file.filename != '':
                    print(f"Processing photo upload for athlete: {athlete.first_name} {athlete.last_name}")
                    print(f"File: {file.filename}")
                    
                    result = save_athlete_photo(file, athlete, current_app)
                    print(f"Photo upload result: {result}")
                    print(f"Athlete image_link after upload: {athlete.image_link}")
                    
                    if result is True:
                        flash(f'Profile image uploaded successfully!', 'success')
                    elif result is False:
                        flash('Invalid file type. Please upload a PNG, JPG, JPEG, or GIF file.', 'error')
                else:
                    print("No file selected or empty filename")
            
            # Commit all changes including photo upload
            db.session.commit()
            print(f"Database committed successfully. Final image_link: {athlete.image_link}")
            flash('Athlete updated successfully!', 'success')
            return redirect(url_for('athletes.index'))
        except Exception as e:
            db.session.rollback()
            print(f"Error updating athlete: {str(e)}")
            flash(f'Error updating athlete: {str(e)}', 'error')
            return render_template('edit_athlete.html', athlete=athlete)
    
    # Process athlete photo for display
    photo_path = get_athlete_photo_path(athlete)
    athlete.photo_path = photo_path
    athlete.fallback_photo = get_athlete_fallback_photo(athlete)
    
    return render_template('edit_athlete.html', athlete=athlete)

@athletes_bp.route('/athlete/delete/<int:athlete_id>', methods=['POST'])
@admin_required_json
def delete(athlete_id):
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

@athletes_bp.route('/import_athletes', methods=['POST'])
@admin_required_json
def import_athletes():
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

@athletes_bp.route('/download_athlete_template')
@admin_required
def download_athlete_template():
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
        return redirect(url_for('athletes.index'))

@athletes_bp.route('/api/athlete_events/<int:athlete_id>', methods=['POST'])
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

@athletes_bp.route('/api/athlete_bio/<int:athlete_id>', methods=['POST'])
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

@athletes_bp.route('/api/athlete_pb/<int:athlete_id>', methods=['POST'])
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
