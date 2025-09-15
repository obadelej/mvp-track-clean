import os
from datetime import datetime
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.utils.decorators import admin_required
from app.models.news import News
from app.services.photo_service import save_news_photo, get_photo_path_with_fallback
from app import db

news_bp = Blueprint('news', __name__)

@news_bp.route('/news')
def index():
    """Display news page"""
    page = request.args.get('page', 1, type=int)
    per_page = 6
    
    news_list = News.query.order_by(News.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    return render_template('news.html', news_list=news_list)

@news_bp.route('/news/<int:news_id>')
def detail(news_id):
    """Display news detail"""
    news = News.query.get_or_404(news_id)
    return render_template('news_detail.html', news=news)

@news_bp.route('/news/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add():
    """Add new news article"""
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        date = request.form['date']
        info = request.form['info']
        
        # Handle image upload using enhanced photo service
        image_link = None
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '':
                image_link = save_news_photo(file, title, date, current_app)
                if image_link:
                    flash('Photo uploaded successfully!', 'success')
                else:
                    flash('Error uploading photo. Please try again.', 'error')
        
        new_news = News(
            title=title,
            author=author,
            date=datetime.strptime(date, '%Y-%m-%d').date(),
            photo=image_link,
            info=info
        )
        
        db.session.add(new_news)
        db.session.commit()
        flash('News article added successfully!', 'success')
        return redirect(url_for('news.index'))
    
    return render_template('add_news.html')

@news_bp.route('/news/edit/<int:news_id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(news_id):
    """Edit news article"""
    news = News.query.get_or_404(news_id)
    
    if request.method == 'POST':
        news.title = request.form['title']
        news.author = request.form['author']
        news.date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
        news.info = request.form['info']
        
        # Handle image upload using enhanced photo service
        if 'photo' in request.files:
            file = request.files['photo']
            if file and file.filename != '':
                image_link = save_news_photo(file, news.title, news.date.strftime('%Y-%m-%d'), current_app)
                if image_link:
                    news.photo = image_link
                    flash('Photo updated successfully!', 'success')
                else:
                    flash('Error updating photo. Please try again.', 'error')
        
        db.session.commit()
        flash('News article updated successfully!', 'success')
        return redirect(url_for('news.index'))
    
    return render_template('edit_news.html', news=news)

@news_bp.route('/news/delete/<int:news_id>', methods=['POST'])
@login_required
@admin_required
def delete(news_id):
    """Delete news article"""
    news = News.query.get_or_404(news_id)
    
    try:
        # Delete photo if it exists
        if news.photo:
            photo_path = os.path.join(current_app.static_folder, news.photo)
            if os.path.exists(photo_path):
                os.remove(photo_path)
        
        db.session.delete(news)
        db.session.commit()
        flash('News article deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting news article: {str(e)}', 'error')
    
    return redirect(url_for('news.index'))
