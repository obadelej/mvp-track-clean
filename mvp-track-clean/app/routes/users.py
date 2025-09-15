from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from werkzeug.security import generate_password_hash
from app import db
from app.models.user import User
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role

users_bp = Blueprint('users', __name__)

@users_bp.route('/users')
@admin_required
def index():
    users_list = User.query.order_by(User.created_at.desc()).all()
    return render_template('users.html', users=users_list)

@users_bp.route('/user/edit/<int:user_id>', methods=['GET', 'POST'])
@admin_required
def edit(user_id):
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        username = request.form['username']
        role = request.form['role']
        new_password = request.form['new_password']
        
        # Check if username is already taken by another user
        existing_user = User.query.filter_by(username=username).first()
        if existing_user and existing_user.id != user_id:
            flash('Username already exists', 'error')
            return render_template('edit_user.html', user=user)
        
        # Update user information
        user.username = username
        user.role = role
        
        # Update password if provided
        if new_password:
            user.password = generate_password_hash(new_password)
        
        db.session.commit()
        flash('User updated successfully!', 'success')
        return redirect(url_for('users.index'))
    
    return render_template('edit_user.html', user=user)

@users_bp.route('/user/delete/<int:user_id>', methods=['POST'])
@admin_required_json
def delete(user_id):
    # Prevent admin from deleting themselves
    if user_id == current_user.id:
        return jsonify({'error': 'You cannot delete your own account'}), 400
    
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': 'User deleted successfully'})
