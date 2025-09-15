#!/usr/bin/env python3
"""
Setup script for Club History functionality
Creates the club_history table and populates it with initial content
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.club_history import ClubHistory

def setup_club_history():
    """Create club_history table and populate with initial content"""
    app = create_app()
    
    with app.app_context():
        # Create the table
        print("Creating club_history table...")
        db.create_all()
        
        # Check if data already exists
        existing_sections = ClubHistory.query.count()
        if existing_sections > 0:
            print(f"Found {existing_sections} existing history sections. Skipping population.")
            return
        
        # Populate with initial content
        print("Populating with initial club history content...")
        
        initial_sections = [
            {
                'section': 'overview',
                'title': 'Brief Overview',
                'content': '''473 MVP track and Field club started in march of 2020. It is an offshoot of Speedzone Athletics Club which was based in Gouyave and produced World and Olympic 400m Champion Kirani James, World Junior bronze medalist Janelle Redhead and 2014 World Junior 400m gold medalist and 2016 Olympics 400m 4th place athlete Machel Cedenio of Trinidad and Tobago.

MVP got affiliated to the (GAA) Grenada Athletics Association in 2020. Since that time the club has steadily grown and now has over 60 registered athletes and has produced a number of carifta representatives and national champions in the past 5 years. 

The club currently is managed by a group of 4 Directors and an Executive body that includes a Chair Person, Vice Chair, Secretary, Treasurer, Public Relations Officer, Human Resource Officer and Legal Adviser.''',
                'order_index': 0
            },
            {
                'section': '2020',
                'title': '2020 - Foundation Year',
                'content': '''473 MVP Track and Field Club was established with a vision to develop young athletes and promote excellence in track and field sports in Grenada.

• Club officially registered
• First training session held
• Initial membership of 15 athletes
• Affiliation with Grenada Athletics Association (GAA)''',
                'order_index': 1
            },
            {
                'section': '2021',
                'title': '2021 - First Achievements',
                'content': '''The club began to make its mark in local competitions.

• First regional competition participation
• 3 athletes qualified for national championships
• Membership grew to 30 athletes
• Established training programs and coaching structure''',
                'order_index': 2
            },
            {
                'section': '2022',
                'title': '2022 - Breakthrough Year',
                'content': '''A year of significant growth and achievements that put 473 MVP on the map.

• Shantay Augustine represented Grenada at Carifta Games
• Club was dominant at national Relay Meet
• Membership expanded to 40 athletes
• Multiple regional competition victories''',
                'order_index': 3
            },
            {
                'section': '2023',
                'title': '2023 - Excellence & Recognition',
                'content': '''The club achieved remarkable success and gained recognition as a leading track and field institution.

• Multiple national records broken
• 8 athletes qualified for Carifta Games in the Bahamas
• Membership reached 60 athletes
• Established international training partnerships''',
                'order_index': 4
            },
            {
                'section': '2024',
                'title': '2024 - Continued Growth',
                'content': '''Building on past successes and expanding our reach and impact.

• International competition participation
• Membership exceeded 65 athletes
• Enhanced coaching and training facilities
• Community outreach programs established''',
                'order_index': 5
            },
            {
                'section': '2025',
                'title': '2025 - Vision for the Future',
                'content': '''Looking ahead with ambitious goals and continued commitment to excellence.

• Olympic pathway development
• International training partnerships
• Community sports development programs
• Target: 100+ active athletes
• Advanced sports science integration''',
                'order_index': 6
            }
        ]
        
        for section_data in initial_sections:
            section = ClubHistory(**section_data)
            db.session.add(section)
            print(f"Added section: {section_data['title']}")
        
        db.session.commit()
        print(f"Successfully created {len(initial_sections)} history sections!")
        
        # Display the created sections
        print("\nCreated sections:")
        for section in ClubHistory.query.order_by(ClubHistory.order_index).all():
            print(f"  {section.order_index}: {section.section} - {section.title}")

if __name__ == '__main__':
    try:
        setup_club_history()
        print("\nClub History setup completed successfully!")
    except Exception as e:
        print(f"Error setting up club history: {e}")
        sys.exit(1)
