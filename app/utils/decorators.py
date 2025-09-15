from functools import wraps
from flask import flash, redirect, url_for, jsonify
from flask_login import current_user
from app.utils.helpers import is_admin_role

def admin_required(f):
    """Decorator to require admin privileges"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not is_admin_role(current_user.role):
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required_json(f):
    """Decorator to require admin privileges for JSON responses"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not is_admin_role(current_user.role):
            return jsonify({'success': False, 'error': 'Access denied. Admin privileges required.'}), 403
        return f(*args, **kwargs)
    return decorated_function
