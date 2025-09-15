#!/usr/bin/env python3
"""
Script to download remote data from Heroku and save to local files
"""

import os
import json
import requests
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

def download_remote_data():
    """Download data from remote Heroku database"""
    print("📥 Downloading data from remote Heroku database...")
    
    # Create data_export directory
    os.makedirs('data_export', exist_ok=True)
    
    # Define tables to download
    tables_to_download = [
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
    
    total_downloaded = 0
    
    with app.app_context():
        for model_class, filename in tables_to_download:
            print(f"\nDownloading {model_class.__name__}...")
            try:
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
                
                # Write to JSON file
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, default=str)
                
                print(f"✅ Downloaded {len(data)} records from {model_class.__name__} to {filename}")
                total_downloaded += len(data)
                
            except Exception as e:
                print(f"❌ Error downloading {model_class.__name__}: {e}")
    
    print(f"\n🎉 Download completed!")
    print(f"Total records downloaded: {total_downloaded}")
    print(f"Data saved to 'data_export' directory")

if __name__ == "__main__":
    download_remote_data()
