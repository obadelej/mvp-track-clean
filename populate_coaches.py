#!/usr/bin/env python3
"""
Script to populate the coaches table with initial data
"""

import os
import sys
from datetime import datetime, timezone

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Coach

def populate_coaches():
    """Populate the coaches table with initial data"""
    
    coaches_data = [
        {
            "first_name": "Albert",
            "last_name": "Joseph",
            "gender": "Male",
            "bio": "",
            "role": "Head Coach",
            "area": "Sprints & Hurdles"
        },
        {
            "first_name": "Shana",
            "last_name": "Perrote",
            "gender": "Female",
            "bio": "",
            "role": "Assistant Coach",
            "area": "Sprints & Hurdles"
        },
        {
            "first_name": "Obadele",
            "last_name": "Joseph",
            "gender": "Male",
            "bio": "",
            "role": "Assistant Coach",
            "area": "Throws, Discus, Shot Put"
        }
    ]
    
    with app.app_context():
        # Check if coaches already exist
        existing_coaches = Coach.query.count()
        if existing_coaches > 0:
            print(f"Found {existing_coaches} existing coaches. Skipping population.")
            return
        
        # Add coaches
        for coach_data in coaches_data:
            coach = Coach(**coach_data)
            db.session.add(coach)
            print(f"Adding coach: {coach_data['first_name']} {coach_data['last_name']}")
        
        # Commit the changes
        db.session.commit()
        print(f"Successfully added {len(coaches_data)} coaches to the database.")

if __name__ == "__main__":
    populate_coaches()
