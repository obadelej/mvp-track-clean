from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.event import Event
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import event_sort_key

events_bp = Blueprint('events', __name__)

@events_bp.route('/events')
@login_required
def index():
    if not current_user.is_authenticated or not current_user.role == 'admin':
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard.index'))
    
    events_list = sorted(Event.query.all(), key=event_sort_key)
    return render_template('events.html', events=events_list)

@events_bp.route('/event/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        event_name = request.form['event_name']
        event_code = request.form['event_code']
        
        new_event = Event(event_name=event_name, event_code=event_code)
        db.session.add(new_event)
        db.session.commit()
        
        flash('Event added successfully!', 'success')
        return redirect(url_for('events.index'))
    
    return render_template('add_event.html')

@events_bp.route('/event/edit/<int:event_id>', methods=['GET', 'POST'])
@admin_required
def edit(event_id):
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        event.event_name = request.form['event_name']
        event.event_code = request.form['event_code']
        
        db.session.commit()
        flash('Event updated successfully!', 'success')
        return redirect(url_for('events.index'))
    
    return render_template('edit_event.html', event=event)

@events_bp.route('/event/delete/<int:event_id>', methods=['POST'])
@admin_required_json
def delete(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    
    return jsonify({'message': 'Event deleted successfully'})
