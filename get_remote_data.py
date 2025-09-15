#!/usr/bin/env python3
"""
Script to get remote data from Heroku and output as JSON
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
from app.models.news import News

app = create_app()

class DateTimeEncoder(json.JSONEncoder):
    """Custom JSON encoder to handle datetime and date objects"""
    def default(self, obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        if isinstance(obj, Decimal):
            return float(obj)
        return super().default(obj)

def get_table_data(model_class):
    """Get data from a table and return as JSON string"""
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
                        record_dict[column.name] = None
                data.append(record_dict)
            
            return json.dumps(data, cls=DateTimeEncoder)
            
    except Exception as e:
        return json.dumps({"error": str(e)})

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Get remote data from specific table')
    parser.add_argument('table', help='Table name to export')
    args = parser.parse_args()
    
    # Map table names to model classes
    table_map = {
        'users': User,
        'categories': Category,
        'events': Event,
        'teams': Team,
        'athletes': Athlete,
        'meets': Meet,
        'calendar': Calendar,
        'performances': Performance,
        'athlete_events': AthleteEvent,
        'athlete_bios': AthleteBio,
        'athlete_pbs': AthletePB,
        'coaches': Coach,
        'management': Management,
        'news': News
    }
    
    if args.table in table_map:
        model_class = table_map[args.table]
        data = get_table_data(model_class)
        print(data)
    else:
        print(json.dumps({"error": f"Unknown table: {args.table}"}))

if __name__ == "__main__":
    main()
