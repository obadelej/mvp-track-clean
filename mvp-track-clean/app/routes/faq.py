from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.faq import FAQ
from app.utils.decorators import admin_required
from datetime import datetime

faq_bp = Blueprint('faq', __name__)

@faq_bp.route('/faq')
@login_required
@admin_required
def index():
    """Display FAQ management page"""
    faq_items = FAQ.get_all_active()
    return render_template('faq/index.html', faq_items=faq_items)

@faq_bp.route('/faq/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_faq():
    """Add a new FAQ item"""
    if request.method == 'POST':
        question = request.form.get('question')
        answer = request.form.get('answer')
        order_index = request.form.get('order_index', 0)
        
        if not question or not answer:
            flash('Question and answer are required', 'error')
            return render_template('faq/add.html')
        
        try:
            order_index = int(order_index)
        except ValueError:
            order_index = 0
        
        new_faq = FAQ(
            question=question,
            answer=answer,
            order_index=order_index
        )
        
        db.session.add(new_faq)
        db.session.commit()
        
        flash('FAQ item added successfully!', 'success')
        return redirect(url_for('faq.index'))
    
    return render_template('faq/add.html')

@faq_bp.route('/faq/edit/<int:faq_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_faq(faq_id):
    """Edit an existing FAQ item"""
    faq_item = FAQ.query.get_or_404(faq_id)
    
    if request.method == 'POST':
        faq_item.question = request.form.get('question')
        faq_item.answer = request.form.get('answer')
        faq_item.order_index = int(request.form.get('order_index', 0))
        faq_item.updated_at = datetime.utcnow()
        
        if not faq_item.question or not faq_item.answer:
            flash('Question and answer are required', 'error')
            return render_template('faq/edit.html', faq_item=faq_item)
        
        db.session.commit()
        flash('FAQ item updated successfully!', 'success')
        return redirect(url_for('faq.index'))
    
    return render_template('faq/edit.html', faq_item=faq_item)

@faq_bp.route('/faq/delete/<int:faq_id>', methods=['POST'])
@login_required
@admin_required
def delete_faq(faq_id):
    """Delete an FAQ item (soft delete by setting is_active to False)"""
    faq_item = FAQ.query.get_or_404(faq_id)
    faq_item.is_active = False
    faq_item.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('FAQ item deleted successfully!', 'success')
    return redirect(url_for('faq.index'))

@faq_bp.route('/faq/restore/<int:faq_id>', methods=['POST'])
@login_required
@admin_required
def restore_faq(faq_id):
    """Restore a deleted FAQ item"""
    faq_item = FAQ.query.get_or_404(faq_id)
    faq_item.is_active = True
    faq_item.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('FAQ item restored successfully!', 'success')
    return redirect(url_for('faq.index'))

@faq_bp.route('/faq/reorder', methods=['POST'])
@login_required
@admin_required
def reorder_faq():
    """Reorder FAQ items"""
    try:
        data = request.get_json()
        faq_orders = data.get('faq_orders', [])
        
        for item in faq_orders:
            faq_id = item.get('id')
            order_index = item.get('order_index')
            if faq_id and order_index is not None:
                faq_item = FAQ.query.get(faq_id)
                if faq_item:
                    faq_item.order_index = order_index
        
        db.session.commit()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400
