#!/usr/bin/env python3
"""
Script to import data from JSON files to Heroku database
"""

import os
import sys
import json
from datetime import datetime, date

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User
from app.models.athlete import Athlete, AthleteEvent, AthleteBio, AthletePB
from app.models.event import Event
from app.models.category import Category
from app.models.team import Team
from app.models.meet import Meet
from app.models.calendar import Calendar
from app.models.performance import Performance
from app.models.coach import Coach
from app.models.management import Management
from app.models.news import News

app = create_app()

def parse_date(date_str):
    """Parse date string to date object"""
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str).date()
    except:
        return None

def parse_datetime(datetime_str):
    """Parse datetime string to datetime object"""
    if not datetime_str:
        return None
    try:
        return datetime.fromisoformat(datetime_str)
    except:
        return None

def import_table_data(model_class, filename, skip_existing=True):
    """Import data from JSON file to database table"""
    try:
        if not os.path.exists(filename):
            print(f"⚠️  File {filename} not found, skipping...")
            return 0
            
        with app.app_context():
            # Read JSON data
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not data:
                print(f"ℹ️  No data found in {filename}")
                return 0
            
            imported_count = 0
            skipped_count = 0
            
            for record_data in data:
                # Handle date and datetime fields
                for key, value in record_data.items():
                    if key in ['birth_date', 'start_date', 'end_date', 'date_done', 'joined_date'] and value:
                        record_data[key] = parse_date(value)
                    elif key in ['created_at'] and value:
                        record_data[key] = parse_datetime(value)
                
                # Check if record already exists (for tables with unique constraints)
                existing_record = None
                if skip_existing:
                    if model_class == User:
                        existing_record = User.query.filter_by(username=record_data.get('username')).first()
                    elif model_class == Athlete:
                        existing_record = Athlete.query.filter_by(
                            first_name=record_data.get('first_name'),
                            last_name=record_data.get('last_name')
                        ).first()
                    elif model_class == Event:
                        existing_record = Event.query.filter_by(event_code=record_data.get('event_code')).first()
                    elif model_class == Team:
                        existing_record = Team.query.filter_by(team_code=record_data.get('team_code')).first()
                    elif model_class == Meet:
                        existing_record = Meet.query.filter_by(meet_code=record_data.get('meet_code')).first()
                    elif model_class == Coach:
                        existing_record = Coach.query.filter_by(
                            first_name=record_data.get('first_name'),
                            last_name=record_data.get('last_name')
                        ).first()
                    elif model_class == Management:
                        existing_record = Management.query.filter_by(
                            first_name=record_data.get('first_name'),
                            last_name=record_data.get('last_name'),
                            role=record_data.get('role')
                        ).first()
                
                if existing_record and skip_existing:
                    skipped_count += 1
                    continue
                
                # Create new record
                try:
                    # Remove id field if it exists (let database auto-generate)
                    if 'id' in record_data:
                        del record_data['id']
                    
                    # Handle special case for Athlete Address field
                    if model_class == Athlete and 'Address' in record_data:
                        record_data['address'] = record_data.pop('Address')
                    
                    new_record = model_class(**record_data)
                    db.session.add(new_record)
                    imported_count += 1
                    
                except Exception as e:
                    print(f"⚠️  Error importing record in {model_class.__name__}: {e}")
                    continue
            
            # Commit all changes
            db.session.commit()
            
            print(f"✅ Imported {imported_count} records to {model_class.__name__}")
            if skipped_count > 0:
                print(f"⏭️  Skipped {skipped_count} existing records")
            
            return imported_count
            
    except Exception as e:
        print(f"❌ Error importing {model_class.__name__}: {e}")
        return 0

def main():
    print("🔧 MVP Track App - Heroku Data Import")
    print("=" * 50)
    
    data_dir = "data_export"
    
    # Import all tables in order (respecting foreign key constraints)
    tables_to_import = [
        (User, f"{data_dir}/users.json"),
        (Category, f"{data_dir}/categories.json"),
        (Event, f"{data_dir}/events.json"),
        (Team, f"{data_dir}/teams.json"),
        (Athlete, f"{data_dir}/athletes.json"),
        (Meet, f"{data_dir}/meets.json"),
        (Calendar, f"{data_dir}/calendar.json"),
        (Performance, f"{data_dir}/performances.json"),
        (AthleteEvent, f"{data_dir}/athlete_events.json"),
        (AthleteBio, f"{data_dir}/athlete_bios.json"),
        (AthletePB, f"{data_dir}/athlete_pbs.json"),
        (Coach, f"{data_dir}/coaches.json"),
        (Management, f"{data_dir}/management.json"),
        (News, f"{data_dir}/news.json")
    ]
    
    total_imported = 0
    
    for model_class, filename in tables_to_import:
        print(f"\nImporting {model_class.__name__}...")
        imported = import_table_data(model_class, filename)
        total_imported += imported
    
    print(f"\n🎉 Import completed!")
    print(f"Total records imported: {total_imported}")
    print("\nYour Heroku database now contains all your local data!")

if __name__ == "__main__":
    main()
