#!/usr/bin/env python3
"""
Script to verify all data was imported correctly to Heroku
"""

import os
import sys

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db, User, Athlete, Event, Team, Meet, Calendar, Category, Performance, AthleteEvent, AthleteBio, AthletePB, Coach, Management
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def verify_data():
    """Verify all data was imported correctly"""
    
    with app.app_context():
        print("🔍 MVP Track App - Heroku Data Verification")
        print("=" * 50)
        
        # Check all tables
        tables = [
            ("Users", User),
            ("Categories", Category),
            ("Events", Event),
            ("Teams", Team),
            ("Athletes", Athlete),
            ("Meets", Meet),
            ("Calendar", Calendar),
            ("Performances", Performance),
            ("Athlete Events", AthleteEvent),
            ("Athlete Bios", AthleteBio),
            ("Athlete PBs", AthletePB),
            ("Coaches", Coach),
            ("Management", Management)
        ]
        
        total_records = 0
        
        for table_name, model in tables:
            count = model.query.count()
            total_records += count
            print(f"✅ {table_name}: {count} records")
        
        print(f"\n📊 Total records in database: {total_records}")
        
        # Show some sample data
        print(f"\n👥 Sample Users:")
        users = User.query.limit(3).all()
        for user in users:
            print(f"  - {user.username} ({user.role})")
        
        print(f"\n🏃 Sample Athletes:")
        athletes = Athlete.query.limit(5).all()
        for athlete in athletes:
            print(f"  - {athlete.first_name} {athlete.last_name} ({athlete.gender})")
        
        print(f"\n🏆 Sample Events:")
        events = Event.query.limit(3).all()
        for event in events:
            print(f"  - {event.event_name} ({event.event_code})")
        
        print(f"\n📈 Sample Performances:")
        performances = Performance.query.limit(3).all()
        for perf in performances:
            athlete_name = f"{perf.athlete.first_name} {perf.athlete.last_name}" if perf.athlete else "Unknown"
            event_name = perf.event.event_name if perf.event else "Unknown"
            print(f"  - {athlete_name}: {perf.mark} in {event_name}")
        
        print(f"\n👨‍💼 Sample Coaches:")
        coaches = Coach.query.limit(3).all()
        for coach in coaches:
            print(f"  - {coach.first_name} {coach.last_name} ({coach.role})")
        
        print(f"\n👔 Sample Management:")
        management = Management.query.limit(3).all()
        for member in management:
            print(f"  - {member.first_name} {member.last_name} ({member.position})")
        
        print(f"\n📅 Sample Calendar Events:")
        calendar_events = Calendar.query.limit(3).all()
        for event in calendar_events:
            print(f"  - {event.activity} on {event.start_date}")
        
        print(f"\n🎉 Data verification completed!")

if __name__ == "__main__":
    verify_data()
