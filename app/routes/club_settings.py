import os
from datetime import datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required
from werkzeug.utils import secure_filename
from app.utils.decorators import admin_required
from app.models.club_settings import ClubSettings
from app.services.photo_service import save_club_logo, change_club_logo, get_club_logo_path

club_settings_bp = Blueprint('club_settings', __name__)

@club_settings_bp.route('/club_settings')
@login_required
@admin_required
def index():
    """Display club settings page"""
    current_logo = get_club_logo_path()
    return render_template('club_settings.html', current_logo=current_logo)

@club_settings_bp.route('/club_settings/upload_logo', methods=['POST'])
@login_required
@admin_required
def upload_logo():
    """Upload new club logo"""
    if 'logo' not in request.files:
        flash('No file selected', 'error')
        return redirect(url_for('club_settings.index'))
    
    file = request.files['logo']
    if file.filename == '':
        flash('No file selected', 'error')
        return redirect(url_for('club_settings.index'))
    
    # Use the enhanced photo service
    if save_club_logo(file, current_app):
        flash('Club logo uploaded successfully!', 'success')
    else:
        flash('Error uploading logo. Please try again.', 'error')
    
    return redirect(url_for('club_settings.index'))

@club_settings_bp.route('/club_settings/change_logo', methods=['POST'])
@login_required
@admin_required
def change_logo():
    """Change to an existing logo"""
    logo_path = request.form.get('logo_path')
    if not logo_path:
        flash('No logo path provided', 'error')
        return redirect(url_for('club_settings.index'))
    
    # Use the enhanced photo service
    if change_club_logo(logo_path):
        flash('Club logo changed successfully!', 'success')
    else:
        flash('Error changing logo. Please try again.', 'error')
    
    return redirect(url_for('club_settings.index'))

@club_settings_bp.route('/club_settings/delete_logo/<path:logo_path>', methods=['POST'])
@login_required
@admin_required
def delete_logo(logo_path):
    """Delete an uploaded logo file"""
    try:
        # Only allow deletion of uploaded logos, not default ones
        if logo_path in ['img/logos/mvp_logo1.png', 'img/logos/mvp_logo2.png', 'img/logos/mvp.png']:
            flash('Cannot delete default logos', 'error')
            return redirect(url_for('club_settings.index'))
        
        # Check if this is the current logo
        current_logo = get_club_logo_path()
        if logo_path == current_logo:
            # Reset to default logo before deleting
            ClubSettings.set_setting('club_logo', 'img/logos/mvp_logo2.png')
            flash('Logo reset to default before deletion', 'info')
        
        # Delete the file
        filepath = os.path.join(current_app.static_folder, logo_path)
        if os.path.exists(filepath):
            os.remove(filepath)
            flash('Logo deleted successfully!', 'success')
        else:
            flash('Logo file not found', 'error')
            
    except Exception as e:
        flash(f'Error deleting logo: {str(e)}', 'error')
    
    return redirect(url_for('club_settings.index'))
