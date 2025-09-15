from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.models.meet import Meet
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role

meets_bp = Blueprint('meets', __name__)

@meets_bp.route('/meets')
@admin_required
def index():
    meets_list = Meet.query.all()
    return render_template('meets.html', meets=meets_list)

@meets_bp.route('/meet/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        meet_name = request.form['meet_name']
        meet_code = request.form['meet_code']
        start_date = request.form['start_date']
        end_date = request.form['end_date']
        facility = request.form['facility']
        location = request.form['location']
        
        new_meet = Meet(
            meet_name=meet_name,
            meet_code=meet_code,
            start_date=datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None,
            end_date=datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None,
            facility=facility,
            location=location
        )
        db.session.add(new_meet)
        db.session.commit()
        
        flash('Meet added successfully!', 'success')
        return redirect(url_for('meets.index'))
    
    return render_template('add_meet.html')

@meets_bp.route('/meet/edit/<int:meet_id>', methods=['GET', 'POST'])
@admin_required
def edit(meet_id):
    meet = Meet.query.get_or_404(meet_id)
    
    if request.method == 'POST':
        meet.meet_name = request.form['meet_name']
        meet.meet_code = request.form['meet_code']
        meet.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date() if request.form['start_date'] else None
        meet.end_date = datetime.strptime(request.form['end_date'], '%Y-%m-%d').date() if request.form['end_date'] else None
        meet.facility = request.form['facility']
        meet.location = request.form['location']
        
        db.session.commit()
        flash('Meet updated successfully!', 'success')
        return redirect(url_for('meets.index'))
    
    return render_template('edit_meet.html', meet=meet)

@meets_bp.route('/meet/<int:meet_id>')
def detail(meet_id):
    meet = Meet.query.get_or_404(meet_id)
    from datetime import date
    return render_template('meet_detail.html', meet=meet, today=date.today())

@meets_bp.route('/meet/delete/<int:meet_id>', methods=['POST'])
@admin_required_json
def delete(meet_id):
    meet = Meet.query.get_or_404(meet_id)
    db.session.delete(meet)
    db.session.commit()
    
    return jsonify({'message': 'Meet deleted successfully'})
