from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.club_history import ClubHistory
from app.utils.decorators import admin_required
from datetime import datetime

club_history_bp = Blueprint('club_history', __name__)

@club_history_bp.route('/club_history')
@login_required
@admin_required
def index():
    """Display club history management page"""
    history_sections = ClubHistory.get_all_active()
    return render_template('club_history/index.html', history_sections=history_sections)

@club_history_bp.route('/club_history/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_section():
    """Add a new history section"""
    if request.method == 'POST':
        section = request.form.get('section')
        title = request.form.get('title')
        content = request.form.get('content')
        order_index = request.form.get('order_index', 0)
        
        if not section or not title:
            flash('Section and title are required', 'error')
            return render_template('club_history/add.html')
        
        try:
            order_index = int(order_index)
        except ValueError:
            order_index = 0
        
        # Check if section already exists
        existing = ClubHistory.query.filter_by(section=section).first()
        if existing:
            flash(f'Section "{section}" already exists', 'error')
            return render_template('club_history/add.html')
        
        new_section = ClubHistory(
            section=section,
            title=title,
            content=content,
            order_index=order_index
        )
        
        db.session.add(new_section)
        db.session.commit()
        
        flash('History section added successfully!', 'success')
        return redirect(url_for('club_history.index'))
    
    return render_template('club_history/add.html')

@club_history_bp.route('/club_history/edit/<int:section_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_section(section_id):
    """Edit an existing history section"""
    section = ClubHistory.query.get_or_404(section_id)
    
    if request.method == 'POST':
        section.section = request.form.get('section')
        section.title = request.form.get('title')
        section.content = request.form.get('content')
        section.order_index = int(request.form.get('order_index', 0))
        section.updated_at = datetime.utcnow()
        
        if not section.section or not section.title:
            flash('Section and title are required', 'error')
            return render_template('club_history/edit.html', section=section)
        
        # Check if section name conflicts with other sections
        existing = ClubHistory.query.filter(
            ClubHistory.section == section.section,
            ClubHistory.id != section_id
        ).first()
        if existing:
            flash(f'Section "{section.section}" already exists', 'error')
            return render_template('club_history/edit.html', section=section)
        
        db.session.commit()
        flash('History section updated successfully!', 'success')
        return redirect(url_for('club_history.index'))
    
    return render_template('club_history/edit.html', section=section)

@club_history_bp.route('/club_history/delete/<int:section_id>', methods=['POST'])
@login_required
@admin_required
def delete_section(section_id):
    """Delete a history section (soft delete by setting is_active to False)"""
    section = ClubHistory.query.get_or_404(section_id)
    section.is_active = False
    section.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('History section deleted successfully!', 'success')
    return redirect(url_for('club_history.index'))

@club_history_bp.route('/club_history/restore/<int:section_id>', methods=['POST'])
@login_required
@admin_required
def restore_section(section_id):
    """Restore a deleted history section"""
    section = ClubHistory.query.get_or_404(section_id)
    section.is_active = True
    section.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('History section restored successfully!', 'success')
    return redirect(url_for('club_history.index'))

@club_history_bp.route('/club_history/reorder', methods=['POST'])
@login_required
@admin_required
def reorder_sections():
    """Reorder history sections"""
    try:
        data = request.get_json()
        section_orders = data.get('section_orders', [])
        
        for item in section_orders:
            section_id = item.get('id')
            order_index = item.get('order_index')
            if section_id and order_index is not None:
                section = ClubHistory.query.get(section_id)
                if section:
                    section.order_index = order_index
        
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@club_history_bp.route('/club_history/preview')
@login_required
@admin_required
def preview():
    """Preview how the history will look on the public page"""
    overview = ClubHistory.get_overview()
    timeline_sections = ClubHistory.get_timeline_sections()
    return render_template('club_history/preview.html', overview=overview, timeline_sections=timeline_sections)
