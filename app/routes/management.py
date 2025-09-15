import os
from datetime import datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required
from werkzeug.utils import secure_filename
from app.utils.decorators import admin_required
from app.models.management import Management
from app.services.photo_service import save_management_photo, get_photo_path_with_fallback
from app import db

management_bp = Blueprint('management', __name__)

@management_bp.route('/management')
def index():
    """Display management page"""
    # Get directors and executives from the management table
    directors = Management.query.filter_by(role='director').order_by(Management.last_name.asc()).all()
    executives = Management.query.filter_by(role='executive').order_by(Management.last_name.asc()).all()
    
    return render_template('management.html', directors=directors, executives=executives)

@management_bp.route('/management/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    """Add new management member"""
    if request.method == 'POST':
        # Handle image upload using enhanced photo service
        image_link = None
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                # Create temporary management object for photo naming
                temp_member = Management(
                    first_name=request.form['first_name'],
                    last_name=request.form['last_name']
                )
                
                # Use enhanced photo service
                if save_management_photo(file, temp_member, current_app):
                    image_link = temp_member.image_link
                    flash('Profile image uploaded successfully!', 'success')
                else:
                    flash('Error uploading image. Please try again.', 'error')
        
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
        return redirect(url_for('management.index'))
    
    return render_template('add_management.html')

@management_bp.route('/management/edit/<int:member_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(member_id):
    """Edit management member"""
    member = Management.query.get_or_404(member_id)
    
    if request.method == 'POST':
        member.first_name = request.form['first_name']
        member.last_name = request.form['last_name']
        member.role = request.form['role']
        member.position = request.form['position']
        member.bio = request.form['bio']
        member.email = request.form['email']
        member.phone = request.form['phone']
        
        # Handle image upload using enhanced photo service
        if 'profile_image' in request.files:
            file = request.files['profile_image']
            if file and file.filename != '':
                if save_management_photo(file, member, current_app):
                    flash('Profile image updated successfully!', 'success')
                else:
                    flash('Error updating image. Please try again.', 'error')
        
        # Parse joined_date
        member.joined_date = datetime.strptime(request.form['joined_date'], '%Y-%m-%d').date()
        
        db.session.commit()
        flash('Management member updated successfully!', 'success')
        return redirect(url_for('management.index'))
    
    return render_template('edit_management.html', member=member)

@management_bp.route('/management/delete/<int:member_id>', methods=['POST'])
@login_required
@admin_required
def delete(member_id):
    """Delete management member"""
    member = Management.query.get_or_404(member_id)
    
    try:
        # Delete profile image if it exists
        if member.image_link:
            image_path = os.path.join(current_app.static_folder, member.image_link)
            if os.path.exists(image_path):
                os.remove(image_path)
        
        db.session.delete(member)
        db.session.commit()
        flash('Management member deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting member: {str(e)}', 'error')
    
    return redirect(url_for('management.index'))

@management_bp.route('/management/<int:member_id>')
def detail(member_id):
    """Display management member detail"""
    member = Management.query.get_or_404(member_id)
    
    # Ensure photo path is valid with fallback
    if member.image_link:
        member.image_link = get_photo_path_with_fallback(
            member.image_link, 
            'img/management/default_profile.png', 
            current_app
        )
    
    return render_template('management_detail.html', member=member)
