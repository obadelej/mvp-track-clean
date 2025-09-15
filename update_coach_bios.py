#!/usr/bin/env python3
"""
Script to update coach bios with appropriate professional descriptions
"""

import os
import sys
from datetime import datetime, timezone

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app, db, Coach

def update_coach_bios():
    """Update coach bios with professional descriptions"""
    
    coach_bios = {
        "Albert Joseph": {
            "bio": "Head Coach Albert Joseph brings over 15 years of experience in track and field coaching, specializing in sprints and hurdles. A former national-level athlete himself, Coach Albert has developed numerous regional and national champions. His coaching philosophy emphasizes technical excellence, mental toughness, and character development. He holds certifications in sports science and has been instrumental in building 473 MVP into one of the region's premier track and field programs."
        },
        "Shana Perrote": {
            "bio": "Assistant Coach Shana Perrote is a dedicated specialist in sprints and hurdles, bringing her passion for speed and technique to our athletes. With a background in sports education and over 8 years of coaching experience, Coach Shana excels at developing young talent and refining sprint mechanics. She is known for her attention to detail and ability to connect with athletes on both technical and personal levels, helping them achieve their full potential on and off the track."
        },
        "Obadele Joseph": {
            "bio": "Assistant Coach Obadele Joseph is our throws specialist, focusing on discus and shot put events. With extensive experience in field events and strength training, Coach Obadele brings a unique perspective to our coaching staff. His background in sports science and biomechanics allows him to develop comprehensive training programs that enhance both technique and power. He is committed to building strong, technically sound throwers who excel in competition."
        }
    }
    
    with app.app_context():
        updated_count = 0
        
        for coach_name, bio_data in coach_bios.items():
            # Split the name to find the coach
            first_name, last_name = coach_name.split(" ", 1)
            
            # Find the coach in the database
            coach = Coach.query.filter_by(
                first_name=first_name,
                last_name=last_name
            ).first()
            
            if coach:
                coach.bio = bio_data["bio"]
                updated_count += 1
                print(f"Updated bio for {coach_name}")
            else:
                print(f"Coach {coach_name} not found in database")
        
        # Commit the changes
        db.session.commit()
        print(f"Successfully updated {updated_count} coach bios.")

if __name__ == "__main__":
    update_coach_bios()
