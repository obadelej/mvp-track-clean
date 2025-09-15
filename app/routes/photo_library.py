"""
Photo Library Routes
Provides comprehensive photo management including upload and selection
"""

from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify, current_app
from flask_login import login_required, current_user
from app.utils.decorators import admin_required
from app.models.athlete import Athlete
from app.models.management import Management
from app.models.news import News
from app.models.club_settings import ClubSettings
from app import db
import os
from werkzeug.utils import secure_filename
from datetime import datetime

photo_library_bp = Blueprint('photo_library', __name__)

@photo_library_bp.route('/admin/photo-library')
@login_required
@admin_required
def photo_library():
    """Main photo library dashboard"""
    
    # Get all photos from different directories
    photos = {
        'athletes': get_photos_from_directory('img/athletes'),
        'management': get_photos_from_directory('img/management'),
        'logos': get_photos_from_directory('img/logos'),
        'news': get_photos_from_directory('news_photos'),
        'club_logos': get_photos_from_directory('club_logos')
    }
    
    # Get current assignments
    current_assignments = get_current_photo_assignments()
    
    return render_template('admin/photo_library.html', 
                         photos=photos,
                         current_assignments=current_assignments)

@photo_library_bp.route('/admin/upload-to-library', methods=['GET', 'POST'])
@login_required
@admin_required
def upload_to_library():
    """Upload photos to the photo library"""
    
    if request.method == 'GET':
        return render_template('admin/upload_to_library.html')
    
    try:
        uploaded_files = request.files.getlist('photos')
        category = request.form.get('category', 'general')
        
        results = []
        
        for file in uploaded_files:
            if file and file.filename != '':
                # Determine upload directory based on category
                if category == 'athletes':
                    upload_dir = 'img/athletes'
                elif category == 'management':
                    upload_dir = 'img/management'
                elif category == 'logos':
                    upload_dir = 'img/logos'
                elif category == 'news':
                    upload_dir = 'news_photos'
                elif category == 'club_logos':
                    upload_dir = 'club_logos'
                else:
                    upload_dir = 'img/general'
                
                # Save file
                result = save_photo_to_library(file, upload_dir, current_app)
                results.append(result)
        
        return jsonify({
            'success': True,
            'message': f'Uploaded {len(results)} photos successfully',
            'results': results
        })
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_library_bp.route('/admin/assign-photo', methods=['POST'])
@login_required
@admin_required
def assign_photo():
    """Assign a photo from the library to a specific entity"""
    
    try:
        photo_path = request.form.get('photo_path')
        entity_type = request.form.get('entity_type')
        entity_id = request.form.get('entity_id')
        
        if not photo_path or not entity_type or not entity_id:
            return jsonify({'success': False, 'error': 'Missing required parameters'})
        
        # Verify photo exists
        full_path = os.path.join(current_app.static_folder, photo_path)
        if not os.path.exists(full_path):
            return jsonify({'success': False, 'error': 'Photo file not found'})
        
        # Assign photo based on entity type
        if entity_type == 'athlete':
            athlete = Athlete.query.get(entity_id)
            if athlete:
                athlete.image_link = photo_path
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': f'Photo assigned to {athlete.first_name} {athlete.last_name}'
                })
        
        elif entity_type == 'management':
            member = Management.query.get(entity_id)
            if member:
                member.image_link = photo_path
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': f'Photo assigned to {member.first_name} {member.last_name}'
                })
        
        elif entity_type == 'news':
            news = News.query.get(entity_id)
            if news:
                news.photo = photo_path
                db.session.commit()
                return jsonify({
                    'success': True,
                    'message': f'Photo assigned to news: {news.title}'
                })
        
        elif entity_type == 'club_logo':
            ClubSettings.set_setting('club_logo', photo_path)
            return jsonify({
                'success': True,
                'message': 'Photo assigned as club logo'
            })
        
        return jsonify({'success': False, 'error': 'Invalid entity type'})
    
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)})

@photo_library_bp.route('/admin/photo-assignments')
@login_required
@admin_required
def photo_assignments():
    """Show current photo assignments and allow reassignment"""
    
    # Get all entities that can have photos
    athletes = Athlete.query.order_by(Athlete.first_name, Athlete.last_name).all()
    management = Management.query.order_by(Management.first_name, Management.last_name).all()
    news_items = News.query.order_by(News.title).all()
    
    # Get current club logo
    current_logo = ClubSettings.get_setting('club_logo')
    
    # Get all available photos
    photos = {
        'athletes': get_photos_from_directory('img/athletes'),
        'management': get_photos_from_directory('img/management'),
        'logos': get_photos_from_directory('img/logos'),
        'news': get_photos_from_directory('news_photos'),
        'club_logos': get_photos_from_directory('club_logos')
    }
    
    return render_template('admin/photo_assignments.html',
                         athletes=athletes,
                         management=management,
                         news_items=news_items,
                         current_logo=current_logo,
                         photos=photos)

def get_photos_from_directory(directory):
    """Get all photos from a specific directory"""
    photos = []
    full_dir = os.path.join(current_app.static_folder, directory)
    
    if os.path.exists(full_dir):
        for file in os.listdir(full_dir):
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.gif')):
                photos.append({
                    'filename': file,
                    'path': f"{directory}/{file}",
                    'size': os.path.getsize(os.path.join(full_dir, file))
                })
    
    return sorted(photos, key=lambda x: x['filename'])

def save_photo_to_library(file, upload_dir, app):
    """Save a photo to the library"""
    if file and file.filename != '':
        # Check file type
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
        if '.' in file.filename and file.filename.rsplit('.', 1)[1].lower() in allowed_extensions:
            # Create filename with timestamp to avoid conflicts
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            name, ext = os.path.splitext(secure_filename(file.filename))
            filename = f"{name}_{timestamp}{ext}"
            
            try:
                # Create directory if it doesn't exist
                full_upload_dir = os.path.join(app.static_folder, upload_dir)
                os.makedirs(full_upload_dir, exist_ok=True)
                
                # Save file
                file_path = os.path.join(full_upload_dir, filename)
                file.save(file_path)
                
                photo_path = f"{upload_dir}/{filename}"
                return {
                    'success': True,
                    'filename': filename,
                    'path': photo_path,
                    'message': f'Photo saved to {upload_dir}'
                }
                
            except Exception as e:
                return {
                    'success': False,
                    'filename': file.filename,
                    'error': str(e)
                }
        else:
            return {
                'success': False,
                'filename': file.filename,
                'error': 'Invalid file type'
            }
    else:
        return {
            'success': False,
            'filename': '',
            'error': 'No file provided'
        }

def get_current_photo_assignments():
    """Get current photo assignments"""
    assignments = {
        'athletes': [],
        'management': [],
        'news': [],
        'club_logo': None
    }
    
    # Get athletes with photos
    athletes_with_photos = Athlete.query.filter(Athlete.image_link.isnot(None)).all()
    for athlete in athletes_with_photos:
        assignments['athletes'].append({
            'id': athlete.id,
            'name': f"{athlete.first_name} {athlete.last_name}",
            'photo': athlete.image_link
        })
    
    # Get management with photos
    management_with_photos = Management.query.filter(Management.image_link.isnot(None)).all()
    for member in management_with_photos:
        assignments['management'].append({
            'id': member.id,
            'name': f"{member.first_name} {member.last_name}",
            'photo': member.image_link
        })
    
    # Get news with photos
    news_with_photos = News.query.filter(News.photo.isnot(None)).all()
    for news in news_with_photos:
        assignments['news'].append({
            'id': news.id,
            'title': news.title,
            'photo': news.photo
        })
    
    # Get club logo
    assignments['club_logo'] = ClubSettings.get_setting('club_logo')
    
    return assignments
