from flask import Blueprint, render_template, flash, redirect, url_for
from flask_login import login_required, current_user
from datetime import datetime
from app.models.athlete import Athlete
from app.models.team import Team
from app.models.event import Event
from app.models.meet import Meet
from app.utils.decorators import admin_required
from app.utils.helpers import is_admin_role

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/dashboard')
@login_required
def index():
    if not current_user.is_authenticated or not is_admin_role(current_user.role):
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('public.index'))
    
    # Get counts for dashboard
    athletes_count = Athlete.query.count()
    teams_count = Team.query.count()
    events_count = Event.query.count()
    meets_count = Meet.query.count()
    
    # Get recent athletes
    recent_athletes = Athlete.query.order_by(Athlete.id.desc()).limit(5).all()
    
    # Get upcoming meets
    upcoming_meets = Meet.query.filter(Meet.start_date >= datetime.now().date()).order_by(Meet.start_date).limit(5).all()
    
    return render_template('dashboard.html', 
                         athletes=athletes_count,
                         teams=teams_count,
                         events=events_count,
                         meets=meets_count,
                         recent_athletes=recent_athletes,
                         upcoming_meets=upcoming_meets)
