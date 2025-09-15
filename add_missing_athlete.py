#!/usr/bin/env python3
"""
Script to help add missing athletes to local database
This script provides a template and helper functions for adding athletes
"""

import os
import sys
import json
from datetime import datetime

# Add the current directory to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def get_next_athlete_id():
    """Get the next available athlete ID"""
    try:
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        if not athletes:
            return 1
        
        max_id = max(athlete.get('id', 0) for athlete in athletes)
        return max_id + 1
    except Exception as e:
        print(f"Error getting next ID: {e}")
        return 1

def create_athlete_template():
    """Create a template for a new athlete"""
    next_id = get_next_athlete_id()
    
    template = {
        "id": next_id,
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

def add_athlete_interactive():
    """Interactive function to add a new athlete"""
    print("🏃 Adding New Athlete to Local Database")
    print("=" * 40)
    
    athlete = create_athlete_template()
    
    print(f"New athlete will have ID: {athlete['id']}")
    print()
    
    # Get athlete information
    athlete['first_name'] = input("First Name: ").strip()
    athlete['last_name'] = input("Last Name: ").strip()
    
    # Get gender
    while athlete['gender'] not in ['M', 'F']:
        athlete['gender'] = input("Gender (M/F): ").strip().upper()
    
    # Get birth date
    birth_date = input("Birth Date (YYYY-MM-DD, optional): ").strip()
    if birth_date:
        athlete['birth_date'] = birth_date
    
    # Get optional fields
    athlete['phone'] = input("Phone (optional): ").strip()
    athlete['email'] = input("Email (optional): ").strip()
    athlete['Address'] = input("Address (optional): ").strip()
    
    # Get image link
    image_link = input("Image link (optional): ").strip()
    if image_link:
        athlete['image_link'] = image_link
    
    return athlete

def save_athlete_to_local(athlete):
    """Save athlete to local athletes.json file"""
    try:
        # Load existing athletes
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        # Add new athlete
        athletes.append(athlete)
        
        # Save back to file
        with open('data_export/athletes.json', 'w', encoding='utf-8') as f:
            json.dump(athletes, f, indent=2, default=str)
        
        print(f"✅ Athlete added successfully!")
        print(f"   Name: {athlete['first_name']} {athlete['last_name']}")
        print(f"   ID: {athlete['id']}")
        print(f"   Gender: {athlete['gender']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving athlete: {e}")
        return False

def add_athlete_from_template(athlete_data):
    """Add athlete from provided data"""
    try:
        # Load existing athletes
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athletes = json.load(f)
        
        # Set ID if not provided
        if not athlete_data.get('id'):
            athlete_data['id'] = get_next_athlete_id()
        
        # Add new athlete
        athletes.append(athlete_data)
        
        # Save back to file
        with open('data_export/athletes.json', 'w', encoding='utf-8') as f:
            json.dump(athletes, f, indent=2, default=str)
        
        print(f"✅ Athlete added successfully!")
        print(f"   Name: {athlete_data['first_name']} {athlete_data['last_name']}")
        print(f"   ID: {athlete_data['id']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving athlete: {e}")
        return False

def main():
    """Main function"""
    print("🏃 MVP Track App - Add Missing Athlete")
    print("=" * 40)
    
    print("This script helps you add the missing athlete to sync with remote.")
    print("Remote shows 68 athletes, local has 67.")
    print()
    
    choice = input("Do you want to add an athlete interactively? (y/n): ").strip().lower()
    
    if choice == 'y':
        athlete = add_athlete_interactive()
        
        # Confirm before saving
        print(f"\n📋 Athlete Summary:")
        print(f"   ID: {athlete['id']}")
        print(f"   Name: {athlete['first_name']} {athlete['last_name']}")
        print(f"   Gender: {athlete['gender']}")
        print(f"   Birth Date: {athlete['birth_date'] or 'Not provided'}")
        print(f"   Phone: {athlete['phone'] or 'Not provided'}")
        print(f"   Email: {athlete['email'] or 'Not provided'}")
        print(f"   Address: {athlete['Address'] or 'Not provided'}")
        print(f"   Image: {athlete['image_link'] or 'Not provided'}")
        
        confirm = input("\nSave this athlete? (y/n): ").strip().lower()
        if confirm == 'y':
            if save_athlete_to_local(athlete):
                print(f"\n🎉 Athlete added! You now have 68 athletes locally.")
                print("Run 'python export_local_data.py' to update the export.")
            else:
                print("Failed to save athlete.")
        else:
            print("Athlete not saved.")
    else:
        print("\n📝 To add an athlete manually:")
        print("1. Edit data_export/athletes.json")
        print("2. Add a new athlete object with the next available ID")
        print("3. Use this template:")
        
        template = create_athlete_template()
        print(json.dumps(template, indent=2))
        
        print("\n4. Run 'python export_local_data.py' to update exports")

if __name__ == "__main__":
    main()
