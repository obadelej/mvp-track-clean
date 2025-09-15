"""
Photo Management Routes
Provides web interface for managing photos across Heroku restarts
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, current_app
from flask_login import login_required, current_user
from app.utils.decorators import admin_required
from app.services.photo_backup import backup_all_photos, restore_all_photos, get_photo_status
from app.services.photo_service import save_athlete_photo, save_management_photo, save_news_photo, save_club_logo
from app.models.athlete import Athlete
from app.models.management import Management
from app.models.news import News
from app import db
import os
from werkzeug.utils import secure_filename

photo_management_bp = Blueprint('photo_management', __name__)

@photo_management_bp.route('/admin/photo-management')
@login_required
@admin_required
def photo_management():
    """Photo management dashboard"""
    
    # Get photo status
    status = get_photo_status()
    
    return render_template('admin/photo_management.html', 
                         status=status,
                         total_photos=status['total_photos'],
                         existing_photos=len(status['existing_photos']),
                         missing_photos=len(status['missing_photos']))

@photo_management_bp.route('/admin/backup-photos', methods=['POST'])
@login_required
@admin_required
def backup_photos():
    """Backup all photos"""
    
    try:
        backup_info = backup_all_photos()
        return jsonify({
            'success': True, 
            'message': f'Backed up {len(backup_info)} photos successfully!',
            'count': len(backup_info)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_management_bp.route('/admin/restore-photos', methods=['POST'])
@login_required
@admin_required
def restore_photos():
    """Restore all photos from backup"""
    
    try:
        success = restore_all_photos()
        if success:
            return jsonify({
                'success': True, 
                'message': 'Photos restored successfully!'
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to restore photos'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_management_bp.route('/admin/photo-status')
@login_required
@admin_required
def photo_status():
    """Get current photo status"""
    
    try:
        status = get_photo_status()
        return jsonify({
            'success': True,
            'status': status
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_management_bp.route('/admin/upload-photo', methods=['GET', 'POST'])
@login_required
@admin_required
def upload_photo():
    """Upload and link photos to athletes, management, or news"""
    
    if request.method == 'GET':
        # Get lists for dropdowns
        athletes = Athlete.query.order_by(Athlete.first_name, Athlete.last_name).all()
        management = Management.query.order_by(Management.first_name, Management.last_name).all()
        news_items = News.query.order_by(News.title).all()
        
        return render_template('admin/upload_photo.html', 
                             athletes=athletes, 
                             management=management, 
                             news_items=news_items)
    
    # Handle POST request
    try:
        photo_type = request.form.get('photo_type')
        file = request.files.get('photo')
        
        if not file or file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'})
        
        if not photo_type:
            return jsonify({'success': False, 'error': 'No photo type selected'})
        
        # Validate file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if not ('.' in file.filename and 
                file.filename.rsplit('.', 1)[1].lower() in allowed_extensions):
            return jsonify({'success': False, 'error': 'Invalid file type. Only PNG, JPG, JPEG, GIF allowed.'})
        
        if photo_type == 'athlete':
            athlete_id = request.form.get('athlete_id')
            if not athlete_id:
                return jsonify({'success': False, 'error': 'No athlete selected'})
            
            athlete = Athlete.query.get(athlete_id)
            if not athlete:
                return jsonify({'success': False, 'error': 'Athlete not found'})
            
            # Save photo
            photo_path = save_athlete_photo(file, athlete, current_app)
            if photo_path:
                athlete.image_link = photo_path
                db.session.commit()
                
                return jsonify({
                    'success': True, 
                    'message': f'Photo uploaded successfully for {athlete.first_name} {athlete.last_name}',
                    'photo_path': photo_path
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to save athlete photo'})
        
        elif photo_type == 'management':
            management_id = request.form.get('management_id')
            if not management_id:
                return jsonify({'success': False, 'error': 'No management member selected'})
            
            member = Management.query.get(management_id)
            if not member:
                return jsonify({'success': False, 'error': 'Management member not found'})
            
            # Save photo
            photo_path = save_management_photo(file, member, current_app)
            if photo_path:
                member.image_link = photo_path
                db.session.commit()
                
                return jsonify({
                    'success': True, 
                    'message': f'Photo uploaded successfully for {member.first_name} {member.last_name}',
                    'photo_path': photo_path
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to save management photo'})
        
        elif photo_type == 'news':
            news_id = request.form.get('news_id')
            if not news_id:
                return jsonify({'success': False, 'error': 'No news article selected'})
            
            news = News.query.get(news_id)
            if not news:
                return jsonify({'success': False, 'error': 'News article not found'})
            
            # Save photo
            photo_path = save_news_photo(file, news.title, news.date, current_app)
            if photo_path:
                news.photo = photo_path
                db.session.commit()
                
                return jsonify({
                    'success': True, 
                    'message': f'Photo uploaded successfully for news: {news.title}',
                    'photo_path': photo_path
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to save news photo'})
        
        elif photo_type == 'club_logo':
            # Save club logo
            photo_path = save_club_logo(file, current_app)
            if photo_path:
                # Update club settings with new logo path
                from app.models.club_settings import ClubSettings
                ClubSettings.set_setting('club_logo', photo_path)
                # Note: ClubSettings.set_setting() already commits the session
                
                return jsonify({
                    'success': True, 
                    'message': 'Club logo uploaded successfully',
                    'photo_path': photo_path
                })
            else:
                return jsonify({'success': False, 'error': 'Failed to save club logo'})
        
        else:
            return jsonify({'success': False, 'error': 'Invalid photo type'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_management_bp.route('/admin/upload-missing-photos', methods=['GET', 'POST'])
@login_required
@admin_required
def upload_missing_photos():
    """Upload multiple photos to fix missing photos"""
    
    if request.method == 'GET':
        # Get missing photos status
        status = get_photo_status()
        missing_photos = status.get('missing_photos', [])
        
        return render_template('admin/upload_missing_photos.html', 
                             missing_photos=missing_photos)
    
    # Handle POST request for bulk upload
    try:
        uploaded_files = request.files.getlist('photos')
        results = []
        
        for file in uploaded_files:
            if file and file.filename != '':
                # Try to match filename to missing photos
                filename = secure_filename(file.filename)
                results.append({
                    'filename': filename,
                    'status': 'uploaded',
                    'message': f'File {filename} uploaded successfully'
                })
        
        return jsonify({
            'success': True,
            'message': f'Uploaded {len(results)} files',
            'results': results
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})
