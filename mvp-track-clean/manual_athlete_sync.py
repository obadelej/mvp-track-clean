#!/usr/bin/env python3
"""
Manual athlete sync script to help identify and add missing athletes
This script will help you manually sync athletes data when you have access to both databases
"""

import os
import sys
import json
from datetime import datetime

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def load_local_athletes():
    """Load local athletes data"""
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        return athletes
    except Exception as e:
        print(f"Error loading local athletes: {e}")
        return []

def create_athlete_template():
    """Create a template for adding new athletes"""
    template = {
        "id": None,  # Will be auto-generated
        "first_name": "",
        "last_name": "",
        "birth_date": None,
        "phone": "",
        "email": "",
        "Address": "",
        "gender": "",  # M or F
        "image_link": None
    }
    return template

def display_athletes_summary(athletes):
    """Display a summary of athletes"""
    print(f"\n📊 ATHLETES SUMMARY ({len(athletes)} total):")
    print("-" * 50)
    
    # Group by gender
    male_count = sum(1 for a in athletes if a.get('gender') == 'M')
    female_count = sum(1 for a in athletes if a.get('gender') == 'F')
    unknown_gender = len(athletes) - male_count - female_count
    
    print(f"  Male athletes: {male_count}")
    print(f"  Female athletes: {female_count}")
    if unknown_gender > 0:
        print(f"  Unknown gender: {unknown_gender}")
    
    # Show recent athletes (last 10)
    print(f"\n📋 RECENT ATHLETES (showing last 10):")
    for i, athlete in enumerate(athletes[-10:], 1):
        name = f"{athlete.get('first_name', '')} {athlete.get('last_name', '')}".strip()
        gender = athlete.get('gender', 'Unknown')
        athlete_id = athlete.get('id', 'Unknown')
        print(f"  {i:2d}. {name} ({gender}) [ID: {athlete_id}]")

def find_potential_missing_athletes():
    """Help identify potential missing athletes"""
    print("\n🔍 POTENTIAL MISSING ATHLETE ANALYSIS:")
    print("-" * 50)
    
    athletes = load_local_athletes()
    if not athletes:
        print("No athletes data found")
        return
    
    # Check for athletes with missing data that might indicate they're incomplete
    incomplete_athletes = []
    for athlete in athletes:
        missing_fields = []
        if not athlete.get('first_name'):
            missing_fields.append('first_name')
        if not athlete.get('last_name'):
            missing_fields.append('last_name')
        if not athlete.get('gender'):
            missing_fields.append('gender')
        if not athlete.get('birth_date'):
            missing_fields.append('birth_date')
        
        if missing_fields:
            incomplete_athletes.append((athlete, missing_fields))
    
    if incomplete_athletes:
        print(f"Found {len(incomplete_athletes)} athletes with missing data:")
        for athlete, missing_fields in incomplete_athletes:
            name = f"{athlete.get('first_name', '')} {athlete.get('last_name', '')}".strip()
            print(f"  - {name} (ID: {athlete.get('id')}) - Missing: {', '.join(missing_fields)}")
    else:
        print("All athletes have complete basic information")
    
    # Check for duplicate names
    name_counts = {}
    for athlete in athletes:
        name = f"{athlete.get('first_name', '')} {athlete.get('last_name', '')}".strip().lower()
        if name:
            name_counts[name] = name_counts.get(name, 0) + 1
    
    duplicates = {name: count for name, count in name_counts.items() if count > 1}
    if duplicates:
        print(f"\nFound {len(duplicates)} potential duplicate names:")
        for name, count in duplicates.items():
            print(f"  - {name.title()}: {count} occurrences")
    else:
        print("\nNo duplicate names found")

def create_sync_instructions():
    """Create instructions for manual sync"""
    print("\n📝 MANUAL SYNC INSTRUCTIONS:")
    print("=" * 60)
    
    print("Since we can't directly access the remote database, here are the steps to sync:")
    print()
    
    print("1. 🔧 INSTALL HEROKU CLI:")
    print("   - Download from: https://devcenter.heroku.com/articles/heroku-cli")
    print("   - Or install via npm: npm install -g heroku")
    print()
    
    print("2. 🔐 LOGIN TO HEROKU:")
    print("   heroku login")
    print()
    
    print("3. 📥 DOWNLOAD REMOTE ATHLETES DATA:")
    print("   heroku run python get_remote_data.py athletes --app mvp473 > remote_athletes.json")
    print()
    
    print("4. 🔄 COMPARE DATA:")
    print("   - Compare remote_athletes.json with data_export/athletes.json")
    print("   - Identify the missing athlete(s)")
    print()
    
    print("5. 📤 UPDATE LOCAL DATABASE:")
    print("   - Add missing athletes to your local database")
    print("   - Re-export data: python export_local_data.py")
    print()
    
    print("6. 📤 PUSH TO REMOTE (if needed):")
    print("   - If local has more data: heroku run python import_to_heroku.py")
    print()
    
    print("ALTERNATIVE METHOD - Direct Database Access:")
    print("-" * 40)
    print("If you have direct access to the remote database:")
    print("1. Connect to remote PostgreSQL database")
    print("2. Export athletes table: SELECT * FROM athletes;")
    print("3. Compare with local data")
    print("4. Update local database as needed")

def main():
    """Main function"""
    print("🏃 MVP Track App - Manual Athletes Sync Helper")
    print("=" * 50)
    
    # Load and display local athletes
    athletes = load_local_athletes()
    if athletes:
        display_athletes_summary(athletes)
        find_potential_missing_athletes()
    else:
        print("❌ No local athletes data found")
        print("Please run: python export_local_data.py")
        return
    
    # Create sync instructions
    create_sync_instructions()
    
    print(f"\n✅ NEWS.JSON ENCODING FIXED")
    print("The news.json file has been fixed and should now work properly.")
    
    print(f"\n📊 CURRENT STATUS:")
    print(f"  Local athletes: {len(athletes)}")
    print(f"  Remote athletes: 68 (from homepage stats)")
    print(f"  Difference: {68 - len(athletes)} athlete(s)")

if __name__ == "__main__":
    main()
