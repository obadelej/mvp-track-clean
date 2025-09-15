#!/usr/bin/env python3
"""
Script to export all data from local database to JSON files
"""

import os
import sys
import json
from datetime import datetime, date
from decimal import Decimal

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

app = create_app()

class DateTimeEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle datetime and date objects"""
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def export_table_data(model_class, filename):
    """Export data from a table to JSON file"""
    try:
        with app.app_context():
            # Query all records
            records = model_class.query.all()
            
            # Convert to dictionary format
            data = []
            for record in records:
                record_dict = {}
                for column in model_class.__table__.columns:
                    try:
                        # Handle special case for Athlete.address column
                        if column.name == 'Address' and model_class == Athlete:
                            value = getattr(record, 'address')
                        else:
                            value = getattr(record, column.name)
                        record_dict[column.name] = value
                    except AttributeError as e:
                        print(f"Warning: Could not get attribute {column.name} from {model_class.__name__}: {e}")
                        record_dict[column.name] = None
                data.append(record_dict)
            
            # Create data_export directory if it doesn't exist
            os.makedirs('data_export', exist_ok=True)
            
            # Write to JSON file
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, cls=DateTimeEncoder)
            
            print(f"✅ Exported {len(data)} records from {model_class.__name__} to {filename}")
            return len(data)
            
    except Exception as e:
        print(f"❌ Error exporting {model_class.__name__}: {e}")
        return 0

def main():
    print("📤 MVP Track App - Local Data Export")
    print("=" * 50)
    
    # Create data_export directory
    os.makedirs('data_export', exist_ok=True)
    
    # Define tables to export in order (respecting foreign key constraints)
    tables_to_export = [
        (User, 'data_export/users.json'),
        (Category, 'data_export/categories.json'),
        (Event, 'data_export/events.json'),
        (Team, 'data_export/teams.json'),
        (Athlete, 'data_export/athletes.json'),
        (Meet, 'data_export/meets.json'),
        (Calendar, 'data_export/calendar.json'),
        (Performance, 'data_export/performances.json'),
        (AthleteEvent, 'data_export/athlete_events.json'),
        (AthleteBio, 'data_export/athlete_bios.json'),
        (AthletePB, 'data_export/athlete_pbs.json'),
        (Coach, 'data_export/coaches.json'),
        (Management, 'data_export/management.json')
    ]
    
    total_exported = 0
    
    for model_class, filename in tables_to_export:
        print(f"\nExporting {model_class.__name__}...")
        exported = export_table_data(model_class, filename)
        total_exported += exported
    
    print(f"\n🎉 Export completed!")
    print(f"Total records exported: {total_exported}")
    print(f"Data saved to 'data_export' directory")
    print("\nYou can now run 'heroku run python import_to_heroku.py' to import this data to Heroku")

if __name__ == "__main__":
    main()
