from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.coach import Coach
from app.utils.decorators import admin_required, admin_required_json
from werkzeug.utils import secure_filename
import os

coaches_bp = Blueprint('coaches', __name__)

@coaches_bp.route('/coaches')
def index():
    coaches_list = Coach.query.order_by(Coach.role.asc(), Coach.last_name.asc()).all()
    return render_template('coaches.html', coaches=coaches_list)

@coaches_bp.route('/coach/<int:coach_id>')
def detail(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    return render_template('coach_detail.html', coach=coach)

@coaches_bp.route('/coach/edit/<int:coach_id>', methods=['GET', 'POST'])
@admin_required
def edit(coach_id):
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
                    filepath = os.path.join(request.app.static_folder, 'athlete_photos', filename)
                    
                    # Save the file
                    file.save(filepath)
                    flash(f'Profile image uploaded successfully!', 'success')
                else:
                    flash('Invalid file type. Please upload a PNG, JPG, JPEG, or GIF file.', 'error')
        
        db.session.commit()
        flash('Coach updated successfully!', 'success')
        return redirect(url_for('coaches.index'))
    
    return render_template('edit_coach.html', coach=coach)

@coaches_bp.route('/coach/delete/<int:coach_id>', methods=['POST'])
@admin_required_json
def delete(coach_id):
    coach = Coach.query.get_or_404(coach_id)
    db.session.delete(coach)
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Coach deleted successfully'})
