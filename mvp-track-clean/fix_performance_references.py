#!/usr/bin/env python3
"""
Script to fix foreign key references in performance data
"""

import os
import sys
import json
from datetime import datetime, date

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from app import app, db, User, Athlete, Event, Team, Meet, Performance, AthleteEvent, AthleteBio, AthletePB
except ImportError as e:
    print(f"Error importing app modules: {e}")
    sys.exit(1)

def parse_datetime(date_str):
    """Parse datetime string from JSON"""
    if not date_str:
        return None
    try:
        return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
    except:
        try:
            return datetime.strptime(date_str, '%Y-%m-%d').date()
        except:
            return None

def fix_performance_references():
    """Fix foreign key references in performance data"""
    try:
        # Load the original performance data
        with open('data_export/performances.json', 'r', encoding='utf-8') as f:
            performance_data = json.load(f)
        
        # Load athlete mapping (old_id -> new_id)
        with open('data_export/athletes.json', 'r', encoding='utf-8') as f:
            athlete_data = json.load(f)
        
        # Create mapping from old athlete IDs to new athlete IDs
        athlete_mapping = {}
        with app.app_context():
            for athlete_record in athlete_data:
                old_id = athlete_record['id']
                # Find the athlete by name in the new database
                athlete = Athlete.query.filter_by(
                    first_name=athlete_record['first_name'],
                    last_name=athlete_record['last_name']
                ).first()
                if athlete:
                    athlete_mapping[old_id] = athlete.id
                    print(f"Mapped athlete {athlete_record['first_name']} {athlete_record['last_name']}: {old_id} -> {athlete.id}")
        
        # Now import performances with corrected references
        imported_count = 0
        skipped_count = 0
        
        with app.app_context():
            for record_data in performance_data:
                # Handle datetime fields
                for field, value in record_data.items():
                    if isinstance(value, str) and ('date' in field.lower() or 'created_at' in field.lower()):
                        record_data[field] = parse_datetime(value)
                
                # Remove id field
                if 'id' in record_data:
                    del record_data['id']
                
                # Fix athlete_id reference
                old_athlete_id = record_data.get('athlete_id')
                if old_athlete_id and old_athlete_id in athlete_mapping:
                    record_data['athlete_id'] = athlete_mapping[old_athlete_id]
                else:
                    print(f"⚠️  Skipping performance - athlete_id {old_athlete_id} not found in mapping")
                    skipped_count += 1
                    continue
                
                # Create new performance record
                try:
                    new_performance = Performance(**record_data)
                    db.session.add(new_performance)
                    imported_count += 1
                except Exception as e:
                    print(f"❌ Error importing performance: {e}")
                    db.session.rollback()
                    continue
            
            # Commit all changes
            db.session.commit()
        
        print(f"✅ Imported {imported_count} performance records")
        print(f"⚠️  Skipped {skipped_count} performance records")
        
        return imported_count
        
    except Exception as e:
        print(f"❌ Error fixing performance references: {e}")
        return 0

def main():
    print("🔧 MVP Track App - Fix Performance References")
    print("=" * 50)
    
    imported = fix_performance_references()
    
    if imported > 0:
        print(f"\n🎉 Performance data import completed!")
        print(f"Total performance records imported: {imported}")
    else:
        print("\n❌ Failed to import performance data.")

if __name__ == "__main__":
    main()
