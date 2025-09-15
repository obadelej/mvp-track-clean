from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os
from config import config

# Initialize extensions
db = SQLAlchemy()
login_manager = LoginManager()

def create_app(config_name=None):
    """Application factory pattern"""
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    
    # Load configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    app.config.from_object(config[config_name])
    
    # Handle Heroku's DATABASE_URL format
    if os.environ.get('FLASK_ENV') == 'production':
        database_url = os.environ.get('DATABASE_URL')
        if database_url and database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
    
    # Initialize extensions with app
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    # Import and register blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.athletes import athletes_bp
    from app.routes.events import events_bp
    from app.routes.performances import performances_bp
    from app.routes.calendar import calendar_bp
    from app.routes.rankings import rankings_bp
    from app.routes.coaches import coaches_bp
    from app.routes.management import management_bp
    from app.routes.users import users_bp
    from app.routes.public import public_bp
    from app.routes.teams import teams_bp
    from app.routes.meets import meets_bp
    from app.routes.news import news_bp
    from app.routes.club_settings import club_settings_bp
    from app.routes.club_history import club_history_bp
    from app.routes.faq import faq_bp
    from app.routes.photo_management import photo_management_bp
    from app.routes.photo_library import photo_library_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(athletes_bp)
    app.register_blueprint(events_bp)
    app.register_blueprint(performances_bp)
    app.register_blueprint(calendar_bp)
    app.register_blueprint(rankings_bp)
    app.register_blueprint(coaches_bp)
    app.register_blueprint(management_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(teams_bp)
    app.register_blueprint(meets_bp)
    app.register_blueprint(news_bp)
    app.register_blueprint(club_settings_bp)
    app.register_blueprint(club_history_bp)
    app.register_blueprint(faq_bp)
    app.register_blueprint(photo_management_bp)
    app.register_blueprint(photo_library_bp)
    
    # Register template filters and globals
    from app.utils.helpers import nl2br_filter, get_club_logo, random_color, random_icon
    app.template_filter('nl2br')(nl2br_filter)
    app.template_filter('random_color')(random_color)
    app.template_filter('random_icon')(random_icon)
    app.template_global('get_club_logo')(get_club_logo)
    
    # User loader for Flask-Login
    from app.models.user import User
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    return app
