from flask import Blueprint, render_template, request, flash, redirect, url_for, jsonify
from flask_login import login_required, current_user
from app import db
from app.models.team import Team
from app.utils.decorators import admin_required, admin_required_json
from app.utils.helpers import is_admin_role

teams_bp = Blueprint('teams', __name__)

@teams_bp.route('/teams')
@admin_required
def index():
    teams_list = Team.query.all()
    return render_template('teams.html', teams=teams_list)

@teams_bp.route('/team/add', methods=['GET', 'POST'])
@admin_required
def add():
    if request.method == 'POST':
        team_name = request.form['team_name']
        team_code = request.form['team_code']
        team_base = request.form['team_base']
        
        new_team = Team(team_name=team_name, team_code=team_code, team_base=team_base)
        db.session.add(new_team)
        db.session.commit()
        
        flash('Team added successfully!', 'success')
        return redirect(url_for('teams.index'))
    
    return render_template('add_team.html')

@teams_bp.route('/team/edit/<int:team_id>', methods=['GET', 'POST'])
@admin_required
def edit(team_id):
    team = Team.query.get_or_404(team_id)
    
    if request.method == 'POST':
        team.team_name = request.form['team_name']
        team.team_code = request.form['team_code']
        team.team_base = request.form['team_base']
        
        db.session.commit()
        flash('Team updated successfully!', 'success')
        return redirect(url_for('teams.index'))
    
    return render_template('edit_team.html', team=team)

@teams_bp.route('/team/delete/<int:team_id>', methods=['POST'])
@admin_required_json
def delete(team_id):
    team = Team.query.get_or_404(team_id)
    db.session.delete(team)
    db.session.commit()
    
    return jsonify({'message': 'Team deleted successfully'})
